import subprocess

remote_code = r"""import psycopg2

conn = psycopg2.connect('postgresql://dbadmin:SsiJakarta@127.0.0.1:41648/ssidarkoerp')
conn.autocommit = True
cur = conn.cursor()
for s in ['idle_in_transaction_session_timeout', 'statement_timeout']:
    cur.execute("SHOW " + s)
    print(s + ": " + str(cur.fetchone()[0]))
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
