import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2

conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()

cur_meta.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='sch_sync' AND table_name='templates';")
print("Templates cols:", [r[0] for r in cur_meta.fetchall()])

cur_meta.execute("SELECT id, name FROM sch_sync.templates WHERE lower(name) LIKE '%pegawai%' OR lower(name) LIKE '%bpi%';")
print("Templates:", cur_meta.fetchall())

cur_meta.execute("SELECT id, name FROM sch_sync.schedules WHERE lower(name) LIKE '%pegawai%' OR lower(name) LIKE '%bpi%';")
print("Schedules:", cur_meta.fetchall())

cur_meta.execute("SELECT id, name FROM sch_sync.schedules LIMIT 10;")
print("Sample Schedules:", cur_meta.fetchall())
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
