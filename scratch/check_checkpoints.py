import subprocess

remote_code = r"""import psycopg2

conn = psycopg2.connect('postgresql://dbadmin:SsiJakarta@127.0.0.1:41648/ssidarkoerp')
conn.autocommit = True
cur = conn.cursor()
try:
    cur.execute("SELECT checkpoints_timed, checkpoints_req, checkpoint_write_time, checkpoint_sync_time FROM pg_stat_bgwriter")
    print("Checkpoints:", cur.fetchone())
except Exception as e:
    print("bgwriter err:", e)

cur.execute('''
SELECT pid, usename, datname, state, backend_xmin, backend_xid, now() - xact_start as age, query
FROM pg_stat_activity
WHERE state = 'idle in transaction'
''')
print("\nAll Idle in Transaction:")
for r in cur.fetchall():
    print(r)

cur.execute('''
SELECT slot_name, restart_lsn, confirmed_flush_lsn, catalog_xmin,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as wal_retained,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) as consumer_lag
FROM pg_replication_slots
''')
print("\nSlots:")
for r in cur.fetchall():
    print(r)
"""

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True)
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
