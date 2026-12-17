import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2

conn_bpi = psycopg2.connect(
    host="ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    port=8832, dbname="bpidarkoerp", user="dbadmin", password="SsiJakarta"
)
cur_bpi = conn_bpi.cursor()

cur_bpi.execute("SELECT * FROM sch_erp_hr.mhs_cabang_hr;")
rows = cur_bpi.fetchall()
print(f"Total rows in mhs_cabang_hr in BPI: {len(rows)}")
for r in rows:
    print(r)

cur_bpi.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='sch_erp_hr' AND table_name='mhs_pegawai_hr';")
cols = [r[0] for r in cur_bpi.fetchall()]
print("\nColumns in mhs_pegawai_hr:", cols)

cur_bpi.execute("SELECT * FROM sch_erp_hr.mhs_pegawai_hr WHERE kode_perusahaan = 'P011' LIMIT 5;")
for r in cur_bpi.fetchall():
    print(dict(zip(cols, r)))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
