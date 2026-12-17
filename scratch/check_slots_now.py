import subprocess, time

remote_code = r'''import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
conn.autocommit = True
cur = conn.cursor()

cur.execute("""
SELECT slot_name, restart_lsn, confirmed_flush_lsn, catalog_xmin,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as wal_retained,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) as consumer_lag
FROM pg_replication_slots
""")
for r in cur.fetchall():
    print("Slot:", r)
'''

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
