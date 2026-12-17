import subprocess

remote_code = r"""import psycopg2

try:
    conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
    cur = conn.cursor()
    cur.execute("SHOW idle_in_transaction_session_timeout")
    print("MBI idle_in_transaction_session_timeout:", cur.fetchone()[0])
    cur.execute("SELECT datname, setconfig FROM pg_db_role_setting s JOIN pg_database d ON s.setdatabase = d.oid")
    print("DB specific settings:", cur.fetchall())
except Exception as e:
    print("MBI err:", e)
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
