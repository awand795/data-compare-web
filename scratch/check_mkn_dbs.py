import subprocess

remote_code = r'''import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=38689, user='dbadmin', password='MknJakarta', dbname='mkndarkoerp')
conn.autocommit = True
cur = conn.cursor()

cur.execute("SELECT datname FROM pg_database WHERE datistemplate = false")
print("Databases on MKN RDS:", cur.fetchall())

cur.execute("""
SELECT pid, usename, datname, state, now() - xact_start as age, query 
FROM pg_stat_activity 
WHERE state = 'idle in transaction'
""")
print("Idle in transaction sessions on MKN:", cur.fetchall())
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
