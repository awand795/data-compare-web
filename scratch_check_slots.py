import json, urllib.request, os, subprocess, time

conns = json.load(urllib.request.urlopen("http://localhost:5300/api/connections"))
targets = {}
for c in conns:
    if c["id"] in ("1782782427132", "1783347507839", "1785482651675"):
        targets[c["id"]] = c

pw = {"1782782427132": "SsiJakarta", "1783347507839": "MknJakarta"}

for cid, c in targets.items():
    key = c.get("sshKeyFile", "")
    kf = "/tmp/key_" + cid + ".pem"
    with open(kf, "w") as f:
        f.write(key)
    os.chmod(kf, 0o600)
    host = c["host"]
    port = str(c["port"])
    db = c["database"].strip()
    user = c["username"]
    lport = str(20000 + int(cid) % 1000)
    cmd = ["ssh", "-i", kf, "-p", str(c["sshPort"]),
           "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=10",
           "-N", "-L", lport + ":" + host + ":" + port,
           c["sshUsername"] + "@" + c["sshHost"]]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(4)
    sql = "SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) FROM pg_replication_slots"
    env = dict(os.environ)
    env["PGPASSWORD"] = pw.get(cid, "")
    try:
        r = subprocess.run(["psql", "-h", "127.0.0.1", "-p", lport, "-U", user,
                            "-d", db, "-tA", "-c", sql],
                           capture_output=True, text=True, env=env, timeout=25)
        print("=== " + c["name"] + " (db=" + db + ") ===")
        print("OUT:", r.stdout.strip())
        print("ERR:", r.stderr.strip()[:200])
    except Exception as e:
        print("=== " + c["name"] + " EXCEPTION: " + str(e))
    p.terminate()
    try:
        p.wait(timeout=5)
    except Exception:
        p.kill()
