import subprocess

remote_code = r'''import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
conn.autocommit = True
cur = conn.cursor()

cur.execute("""
SELECT pid, usename, datname, state, backend_xmin, backend_xid, now() - xact_start as age, query 
FROM pg_stat_activity 
WHERE (backend_xmin IS NOT NULL OR xact_start IS NOT NULL) AND pid <> pg_backend_pid()
ORDER BY xact_start ASC NULLS LAST
""")
print("Active transactions:")
for r in cur.fetchall():
    print(r)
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
