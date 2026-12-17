import subprocess

remote_code = r'''import psycopg2, time

conn = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
conn.autocommit = True
cur = conn.cursor()

print("1. Setting idle_in_transaction_session_timeout for ssidarkoerp & bpidarkoerp...")
cur.execute("ALTER DATABASE ssidarkoerp SET idle_in_transaction_session_timeout = '15min';")
cur.execute("ALTER DATABASE bpidarkoerp SET idle_in_transaction_session_timeout = '15min';")
print("-> Successfully set to 15min for both databases!")

print("\n2. Finding and terminating idle-in-transaction sessions for user reza...")
cur.execute("""
SELECT pid, usename, datname, state, now() - xact_start as age, query 
FROM pg_stat_activity 
WHERE usename = 'reza' AND state = 'idle in transaction'
""")
idle_sessions = cur.fetchall()
for row in idle_sessions:
    pid = row[0]
    print(f"Terminating PID {pid} (age: {row[4]})...")
    cur.execute(f"SELECT pg_terminate_backend({pid})")
    print(f"-> PID {pid} terminated: {cur.fetchone()[0]}")

if not idle_sessions:
    print("No idle in transaction session found for user reza.")

print("\n3. Verifying database settings in pg_db_role_setting...")
cur.execute("""
SELECT d.datname, s.setconfig 
FROM pg_db_role_setting s 
JOIN pg_database d ON s.setdatabase = d.oid
WHERE d.datname IN ('ssidarkoerp', 'bpidarkoerp', 'mbidarkopos', 'tpidarkopos')
""")
for r in cur.fetchall():
    print(f"DB: {r[0]} -> {r[1]}")

print("\n4. Running CHECKPOINT to recycle WAL segments...")
try:
    cur.execute("CHECKPOINT;")
    print("-> CHECKPOINT completed!")
except Exception as e:
    print("-> CHECKPOINT note:", e)

time.sleep(2)

print("\n5. Checking replication slot status...")
cur.execute("""
SELECT slot_name, database, active, restart_lsn, confirmed_flush_lsn, catalog_xmin,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as wal_retained,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) as consumer_lag
FROM pg_replication_slots
""")
for r in cur.fetchall():
    print("Slot:", r)

cur.close()
conn.close()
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
