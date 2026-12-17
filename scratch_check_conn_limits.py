import json, urllib.request, os, subprocess, time

# Fetch connections from backend API
conns = json.load(urllib.request.urlopen("http://localhost:5300/api/connections"))

targets = {}
for c in conns:
    if c.get("name") in ("P001-SSI-ERP", "P003-MKN-ERP", "P011-BPI-ERP"):
        targets[c["name"]] = c

pw = {"P001-SSI-ERP": "SsiJakarta", "P003-MKN-ERP": "MknJakarta"}

def query(conn, sql):
    key = conn.get("sshKeyFile", "")
    kf = "/tmp/key_" + conn["name"].replace(" ", "_") + ".pem"
    with open(kf, "w") as f:
        f.write(key)
    os.chmod(kf, 0o600)
    host = conn["host"]
    port = str(conn["port"])
    db = conn["database"].strip()
    user = conn["username"]
    lport = str(21000 + hash(conn["name"]) % 900)
    cmd = ["ssh", "-i", kf, "-p", str(conn["sshPort"]), "-o", "StrictHostKeyChecking=no",
           "-o", "ConnectTimeout=10", "-N", "-L", lport + ":" + host + ":" + port,
           conn["sshUsername"] + "@" + conn["sshHost"]]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    try:
        pwarg = pw.get(conn["name"])
        if pwarg:
            os.environ["PGPASSWORD"] = pwarg
            r = subprocess.run(["psql", "-h", "127.0.0.1", "-p", lport, "-U", user, "-d", db, "-t", "-A", "-c", sql],
                               capture_output=True, text=True, timeout=30)
            return r.stdout.strip(), r.stderr.strip()
        else:
            return "(no password in script)", ""
    finally:
        p.terminate()
        try:
            p.wait(timeout=3)
        except Exception:
            p.kill()

for name in ("P001-SSI-ERP", "P003-MKN-ERP", "P011-BPI-ERP"):
    c = targets.get(name)
    if not c:
        print(name, "NOT FOUND in API")
        continue
    print("===", name, "db=" + c["database"], "===")
    out, err = query(c, "SELECT 'max_conn=' || setting FROM pg_settings WHERE name='max_connections' UNION ALL SELECT 'conn_count=' || count(*) FROM pg_stat_activity;")
    if out:
        for line in out.splitlines():
            print(" ", line)
    else:
        print("  ERR:", err[:200])
