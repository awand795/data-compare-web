import subprocess

remote_code = r"""import psycopg2

conn = psycopg2.connect('postgresql://dbadmin:SsiJakarta@127.0.0.1:41648/ssidarkoerp')
cur = conn.cursor()
for setting in ['wal_keep_size', 'min_wal_size', 'max_wal_size', 'max_slot_wal_keep_size', 'checkpoint_timeout', 'wal_segment_size']:
    try:
        cur.execute("SHOW " + setting)
        print(setting + ": " + str(cur.fetchone()[0]))
    except Exception as e:
        print(setting + ": " + str(e))
        conn.rollback()

cur.execute("SELECT now(), pg_current_wal_lsn(), pg_walfile_name(pg_current_wal_lsn())")
print("Current WAL:", cur.fetchone())

cur.execute('''
SELECT slot_name, database, active, restart_lsn, confirmed_flush_lsn,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as wal_retained,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) as consumer_lag
FROM pg_replication_slots
''')
for r in cur.fetchall():
    print("Slot:", r)

cur.execute('''
SELECT pid, usename, datname, state, backend_xmin, age(backend_xmin), now() - xact_start, query
FROM pg_stat_activity
WHERE backend_xmin IS NOT NULL OR xact_start IS NOT NULL
ORDER BY xact_start ASC NULLS LAST
LIMIT 5
''')
print("Transactions holding xmin:")
for r in cur.fetchall():
    print("Tx:", r)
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
