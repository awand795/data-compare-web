import json, urllib.request, os, subprocess, time

conns = json.load(urllib.request.urlopen("http://localhost:5300/api/connections"))
targets = {}
for c in conns:
    if c.get("name") in ("P001-SSI-ERP", "P003-MKN-ERP"):
        targets[c["name"]] = c

pw = {"P001-SSI-ERP": "SsiJakarta", "P003-MKN-ERP": "MknJakarta"}
procs = []
tunnels = {}
try:
    for name, conn in targets.items():
        key = conn.get("sshKeyFile", "")
        kf = "/tmp/key_" + name.replace(" ", "_") + ".pem"
        with open(kf, "w") as f:
            f.write(key)
        os.chmod(kf, 0o600)
        host = conn["host"]
        port = str(conn["port"])
        lport = str(22000 + hash(name) % 900)
        cmd = ["ssh", "-i", kf, "-p", str(conn["sshPort"]), "-o", "StrictHostKeyChecking=no",
               "-o", "ConnectTimeout=10", "-N", "-L", lport + ":" + host + ":" + port,
               conn["sshUsername"] + "@" + conn["sshHost"]]
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tunnels[name] = (lport, conn)
        procs.append(p)
    time.sleep(3)

    def query(name, sql):
        lport, conn = tunnels[name]
        os.environ["PGPASSWORD"] = pw[name]
        r = subprocess.run(["psql", "-h", "127.0.0.1", "-p", lport, "-U", conn["username"],
                            "-d", conn["database"].strip(), "-t", "-A", "-c", sql],
                           capture_output=True, text=True, timeout=30)
        return r.stdout.strip(), r.stderr.strip()

    for name in targets:
        print("===", name, "===")
        for label, sql in [
            ("slots", "SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS wal, restart_lsn::text, confirmed_flush_lsn::text FROM pg_replication_slots WHERE slot_name LIKE '%erp_shared'"),
            ("walsenders", "SELECT slot_name, state, sent_lsn::text, write_lsn::text, flush_lsn::text, replay_lsn::text, sync_state FROM pg_stat_replication WHERE slot_name LIKE '%erp_shared'"),
            ("recent_wal", "SELECT now() AS ts, pg_current_wal_lsn()::text AS cur_lsn"),
        ]:
            out, err = query(name, sql)
            print("---", label, "---")
            if out:
                print(out)
            else:
                print("ERR:", err[:150])
finally:
    for p in procs:
        p.terminate()
