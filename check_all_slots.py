import psycopg2

configs = [
    {"name": "SSI", "port": 41648, "db": "ssidarkoerp", "user": "dbadmin", "password": "SsiJakarta"},
    {"name": "MKN", "port": 38689, "db": "mkndarkoerp", "user": "dbadmin", "password": "MknJakarta"},
    {"name": "BPI", "port": 41019, "db": "bpidarkoerp", "user": "dbadmin", "password": "SsiJakarta"}
]

for c in configs:
    try:
        conn = psycopg2.connect(host="127.0.0.1", port=c['port'], database=c['db'], user=c['user'], password=c['password'])
        cur = conn.cursor()
        cur.execute("SELECT slot_name, plugin, slot_type, active, restart_lsn, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as lag, active_pid FROM pg_replication_slots")
        rows = cur.fetchall()
        print(f"\n--- {c['name']} ---")
        for r in rows:
            print(f"Slot: {r[0]}, Active: {r[3]}, Lag: {r[5]}, PID: {r[6]}")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"\n--- {c['name']} --- Error: {e}")
