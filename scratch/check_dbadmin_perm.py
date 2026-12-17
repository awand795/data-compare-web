import subprocess

remote_code = r"""import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur = conn.cursor()
cur.execute("SELECT rolname, rolsuper, rolinherit, rolcreaterole, rolcreatedb FROM pg_roles WHERE rolname = 'dbadmin'")
print("dbadmin role:", cur.fetchone())

cur.execute("SELECT pg_has_role('dbadmin', 'rds_superuser', 'MEMBER')")
print("is rds_superuser:", cur.fetchone()[0])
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
