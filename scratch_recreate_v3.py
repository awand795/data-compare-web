import json, urllib.request, os, subprocess, time

# ============================================================
# Step 1: Open SSH tunnels to SSI & MKN RDS and get exact
#         publication table lists from the source DBs
# ============================================================
conns = json.load(urllib.request.urlopen("http://localhost:5300/api/connections"))
targets = {}
for c in conns:
    if c["id"] in ("1782782427132", "1783347507839", "1785482651675"):
        targets[c["id"]] = c

pw = {"1782782427132": "SsiJakarta", "1783347507839": "MknJakarta", "1785482651675": "SsiJakarta"}

def query_slots(cid, sql):
    c = targets[cid]
    key = c.get("sshKeyFile", "")
    kf = "/tmp/key2_" + cid + ".pem"
    with open(kf, "w") as f:
        f.write(key)
    os.chmod(kf, 0o600)
    host = c["host"]; port = str(c["port"]); db = c["database"].strip(); user = c["username"]
    lport = str(30000 + int(cid) % 1000)
    cmd = ["ssh", "-i", kf, "-p", str(c["sshPort"]),
           "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=10",
           "-N", "-L", lport + ":" + host + ":" + port,
           c["sshUsername"] + "@" + c["sshHost"]]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(4)
    env = dict(os.environ)
    env["PGPASSWORD"] = pw.get(cid, "")
    try:
        r = subprocess.run(["psql", "-h", "127.0.0.1", "-p", lport, "-U", user,
                            "-d", db, "-tA", "-c", sql],
                           capture_output=True, text=True, env=env, timeout=30)
        return r.stdout.strip()
    finally:
        p.terminate()
        try: p.wait(timeout=5)
        except Exception: p.kill()

# Get table lists from publications (authoritative)
ssi_tables = query_slots("1782782427132",
    "SELECT schemaname || '.' || tablename FROM pg_publication_tables WHERE pubname = 'pub_slot_p001_ssi_erp_shared' ORDER BY 1")
mkn_tables = query_slots("1783347507839",
    "SELECT schemaname || '.' || tablename FROM pg_publication_tables WHERE pubname = 'pub_slot_p003_mkn_erp_shared' ORDER BY 1")

print("SSI tables count:", len(ssi_tables.splitlines()) if ssi_tables else 0)
print("MKN tables count:", len(mkn_tables.splitlines()) if mkn_tables else 0)

# ============================================================
# Step 2: Build connector configs (template from BPI)
# ============================================================
def build_config(slot_name, pub_name, dbname, dbport, server_name, topic_route, table_list):
    tables = ",".join(t for t in table_list.splitlines() if t.strip())
    if "public._dbz_heartbeat" not in tables:
        tables = tables + ",public._dbz_heartbeat"
    return {
        "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
        "plugin.name": "pgoutput",
        "slot.name": slot_name,
        "publication.name": pub_name,
        "publication.autocreate.mode": "filtered",
        "heartbeat.interval.ms": "10000",
        "heartbeat.action.query": "INSERT INTO public._dbz_heartbeat(id, ts) VALUES(1, now()) ON CONFLICT(id) DO UPDATE SET ts = EXCLUDED.ts",
        "slot.drop.on.stop": "false",
        "database.sslmode": "disable",
        "time.precision.mode": "connect",
        "tasks.max": "1",
        "database.hostname": "tasks.backend",
        "database.port": str(dbport),
        "database.user": "dbadmin",
        "database.password": pw["1782782427132"] if dbname == "ssidarkoerp" else pw["1783347507839"],
        "database.dbname": dbname,
        "snapshot.mode": "initial",
        "database.connect.timeout.ms": "30000",
        "database.server.name": server_name,
        "topic.prefix": server_name,
        "transforms": "route,unwrap,rename,castBool,castInt,dropHeartbeat",
        "transforms.route.type": "org.apache.kafka.connect.transforms.RegexRouter",
        "transforms.route.regex": "([^\\.]+)\\.([^\\.]+)\\.([^\\.]+)",
        "transforms.route.replacement": topic_route,
        "transforms.unwrap.type": "io.debezium.transforms.ExtractNewRecordState",
        "transforms.unwrap.drop.tombstones": "false",
        "transforms.unwrap.delete.handling.mode": "rewrite",
        "transforms.unwrap.add.fields": "ts_ms",
        "transforms.rename.type": "org.apache.kafka.connect.transforms.ReplaceField$Value",
        "transforms.rename.renames": "__deleted:is_deleted,__ts_ms:version",
        "transforms.castBool.type": "org.apache.kafka.connect.transforms.Cast$Value",
        "transforms.castBool.spec": "is_deleted:boolean",
        "transforms.castInt.type": "org.apache.kafka.connect.transforms.Cast$Value",
        "transforms.castInt.spec": "is_deleted:int8",
        "predicates": "isHeartbeat",
        "predicates.isHeartbeat.type": "org.apache.kafka.connect.transforms.predicates.TopicNameMatches",
        "predicates.isHeartbeat.pattern": ".*_dbz_heartbeat",
        "transforms.dropHeartbeat.type": "org.apache.kafka.connect.transforms.Filter",
        "transforms.dropHeartbeat.predicate": "isHeartbeat",
        "table.include.list": tables,
        "decimal.handling.mode": "double",
        "key.converter": "org.apache.kafka.connect.json.JsonConverter",
        "key.converter.schemas.enable": "true",
        "value.converter": "org.apache.kafka.connect.json.JsonConverter",
        "value.converter.schemas.enable": "true"
    }

ssi_cfg = build_config("slot_p001_ssi_erp_shared", "pub_slot_p001_ssi_erp_shared",
                       "ssidarkoerp", 42003, "source-p001_ssi_erp-shared",
                       "cdc_p001_ssi_erp_$2_$3", ssi_tables)
mkn_cfg = build_config("slot_p003_mkn_erp_shared", "pub_slot_p003_mkn_erp_shared",
                       "mkndarkoerp", 35069, "source-p003_mkn_erp-shared",
                       "cdc_p003_mkn_erp_$2_$3", mkn_tables)

# ============================================================
# Step 3: Recreate connectors + update BPI port
# ============================================================
def http(method, url, body=None):
    req = urllib.request.Request(url, method=method)
    req.add_header("Content-Type", "application/json")
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req, data) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

BASE = "http://localhost:8083/connectors"

# Create SSI
st, resp = http("POST", BASE, {"name": "source-p001_ssi_erp-shared", "config": ssi_cfg})
print("CREATE SSI:", st, resp[:300])
time.sleep(2)

# Create MKN
st, resp = http("POST", BASE, {"name": "source-p003_mkn_erp-shared", "config": mkn_cfg})
print("CREATE MKN:", st, resp[:300])
time.sleep(2)

# Update BPI port to new tunnel 39465
st, cfg_raw = http("GET", BASE + "/source-p011_bpi_erp-shared/config")
if st == 200:
    cfg = json.loads(cfg_raw)
    cfg["database.port"] = "39465"
    cfg["database.hostname"] = "tasks.backend"
    st, resp = http("PUT", BASE + "/source-p011_bpi_erp-shared/config", cfg)
    print("UPDATE BPI:", st, resp[:200])
    http("POST", BASE + "/source-p011_bpi_erp-shared/restart?includeTasks=true")

print("\nWaiting 25s for tasks...")
time.sleep(25)

# ============================================================
# Step 4: Verify status
# ============================================================
for name in ["source-p001_ssi_erp-shared", "source-p003_mkn_erp-shared", "source-p011_bpi_erp-shared"]:
    st, resp = http("GET", BASE + "/" + name + "/status")
    try:
        j = json.loads(resp)
        conn_state = j.get("connector", {}).get("state")
        tasks = j.get("tasks", [])
        task_state = tasks[0].get("state") if tasks else "NONE"
        trace = tasks[0].get("trace", "")[:400] if task_state == "FAILED" else ""
        print(f"{name}: Connector={conn_state}, Task={task_state}")
        if trace:
            print(f"  TRACE: {trace}")
    except Exception as e:
        print(f"{name}: {st} {resp[:200]}")
