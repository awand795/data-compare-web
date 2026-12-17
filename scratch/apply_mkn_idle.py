import subprocess

remote_code = r'''import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=38689, user='dbadmin', password='MknJakarta', dbname='mkndarkoerp')
conn.autocommit = True
cur = conn.cursor()

print("1. Setting idle_in_transaction_session_timeout for mkndarkoerp & mkndarkogl...")
cur.execute("ALTER DATABASE mkndarkoerp SET idle_in_transaction_session_timeout = '15min';")
cur.execute("ALTER DATABASE mkndarkogl SET idle_in_transaction_session_timeout = '15min';")
print("-> Successfully set to 15min!")

print("\n2. Verifying database settings in pg_db_role_setting...")
cur.execute("""
SELECT d.datname, s.setconfig 
FROM pg_db_role_setting s 
JOIN pg_database d ON s.setdatabase = d.oid
WHERE d.datname IN ('mkndarkoerp', 'mkndarkogl')
""")
for r in cur.fetchall():
    print(f"DB: {r[0]} -> {r[1]}")

print("\n3. Testing in new session to verify SHOW idle_in_transaction_session_timeout...")
conn2 = psycopg2.connect(host='127.0.0.1', port=38689, user='dbadmin', password='MknJakarta', dbname='mkndarkoerp')
cur2 = conn2.cursor()
cur2.execute("SHOW idle_in_transaction_session_timeout")
print("New session timeout value:", cur2.fetchone()[0])
cur2.close()
conn2.close()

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
