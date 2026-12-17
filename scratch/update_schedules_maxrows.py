import subprocess

code = '''
import psycopg2

conn = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
conn.autocommit = True
cur = conn.cursor()

cur.execute("UPDATE sch_sync.telegram_schedules SET max_rows = 0;")
print("Successfully set max_rows = 0 for ALL schedules!")
cur.execute("SELECT id, name, view_name, max_rows FROM sch_sync.telegram_schedules;")
for r in cur.fetchall():
    print(r)
'''

cmd = [
    "ssh", "-i", "ssh-keys/awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)
