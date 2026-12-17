import subprocess

remote_code = r"""import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=8832, user='postgres', password='postgre!PowerData@202608', dbname='data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT id, name, host, port, database, username FROM sch_sync.tbl_connection WHERE name LIKE '%MBI%' OR name LIKE '%MPI%' OR name LIKE '%SSI%' OR name LIKE '%MKN%'")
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
