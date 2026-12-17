import subprocess

remote_code = r'''import subprocess, psycopg2

# Check active autossh/ssh for MKN
ps = subprocess.check_output("ps aux | grep -E 'ssh.*(mkn|38689)' | grep -v grep", shell=True, text=True)
print("MKN tunnels:\n", ps)

# Try connecting to port 38689
try:
    conn = psycopg2.connect(host='127.0.0.1', port=38689, user='dbadmin', password='MknJakarta', dbname='mkndarkoerp')
    cur = conn.cursor()
    cur.execute("SELECT current_database(), now()")
    print("Connected to MKN:", cur.fetchone())
    
    cur.execute("SHOW idle_in_transaction_session_timeout")
    print("Current MKN timeout:", cur.fetchone()[0])
    
    cur.execute("""
    SELECT slot_name, database, active, restart_lsn, confirmed_flush_lsn,
           pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as wal_retained,
           pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) as consumer_lag
    FROM pg_replication_slots
    """)
    for r in cur.fetchall():
        print("MKN Slot:", r)
except Exception as e:
    print("MKN conn err:", e)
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
