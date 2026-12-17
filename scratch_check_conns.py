import json, urllib.request, os, subprocess, time

conns = json.load(urllib.request.urlopen("http://localhost:5300/api/connections"))
targets = {}
for c in conns:
    if c["id"] in ("1782782427132", "1783347507839", "1785482651675"):
        targets[c["id"]] = c

pw = {"1782782427132": "SsiJakarta", "1783347507839": "MknJakarta"}

for cid, c in targets.items():
    key = c.get("sshKeyFile", "")
    kf = "/tmp/key2_" + cid + ".pem"
    with open(kf, "w") as f:
        f.write(key)
    os.chmod(kf, 0o600)
    host = c["host"]
    port = str(c["port"])
    db = c["database"].strip()
    user = c["username"]
    lport = str(30000 + int(cid) % 1000)
    cmd = ["ssh", "-i", kf, "-p", str(c["sshPort"]),
           "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=10",
           "-N", "-L", lport + ":" + host + ":" + port,
           c["sshUsername"] + "@" + c["sshHost"]]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(4)
    env = dict(os.environ)
    env["PGPASSWORD"] = pw.get(cid, "")
    base = ["psql", "-h", "127.0.0.1", "-p", lport, "-U", user, "-d", db, "-tA"]
    try:
        print("=== " + c["name"] + " ===")
        r1 = subprocess.run(base + ["-c",
            "SELECT 'slots: '||count(*) FROM pg_replication_slots"],
            capture_output=True, text=True, env=env, timeout=20)
        print(r1.stdout.strip() if r1.stdout.strip() else r1.stderr.strip()[:200])
        r2 = subprocess.run(base + ["-c",
            "SELECT 'active_conns: '||count(*) FROM pg_stat_activity"],
            capture_output=True, text=True, env=env, timeout=20)
        print(r2.stdout.strip() if r2.stdout.strip() else r2.stderr.strip()[:200])
        r3 = subprocess.run(base + ["-c",
            "SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) FROM pg_replication_slots"],
            capture_output=True, text=True, env=env, timeout=20)
        print(r3.stdout.strip() if r3.stdout.strip() else r3.stderr.strip()[:200])
    except Exception as e:
        print("EXCEPTION: " + str(e))
    p.terminate()
    try:
        p.wait(timeout=5)
    except Exception:
        p.kill()
