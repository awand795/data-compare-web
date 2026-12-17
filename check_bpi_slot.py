import psycopg2
conn = psycopg2.connect('postgresql://dbadmin:SsiJakarta@127.0.0.1:41019/bpidarkoerp')
cur = conn.cursor()
cur.execute("SELECT slot_name, plugin, slot_type, active, restart_lsn, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as lag FROM pg_replication_slots")
print(cur.fetchall())
