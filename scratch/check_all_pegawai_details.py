import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def q_ch(sql):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--database", "dw_erp", "--query", sql], capture_output=True, text=True)
    return p.stdout.strip()

print("=== 1. ALL MV FOR ms_pegawai_hr ===")
print(q_ch("SHOW TABLES LIKE 'mv_ms_pegawai_hr%'"))

print("\n=== 2. ALL RAW CDC TABLES FOR PEGAWAI ===")
print(q_ch("SHOW TABLES LIKE '%pegawai%'"))

print("\n=== 3. CHECK BPI POSTGRES FOR mhs_pegawai_hr ===")
import psycopg2
conn_bpi = psycopg2.connect(
    host="ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    port=8832, dbname="bpidarkoerp", user="postgres", password="postgre!PowerData@202608"
)
cur_bpi = conn_bpi.cursor()

cur_bpi.execute("SELECT count(1) FROM sch_erp_hr.mhs_pegawai_hr WHERE kode_perusahaan = 'P011';")
print("Total rows in PG BPI (kode_perusahaan='P011'):", cur_bpi.fetchone()[0])

cur_bpi.execute("SELECT count(1) FROM sch_erp_hr.mhs_pegawai_hr;")
print("Total rows in PG BPI (without filter):", cur_bpi.fetchone()[0])

cur_bpi.execute("SELECT kode_perusahaan, count(1) FROM sch_erp_hr.mhs_pegawai_hr GROUP BY 1;")
print("Group by kode_perusahaan in PG BPI:", cur_bpi.fetchall())

print("\n=== 4. CHECK SINK CONNECTOR TOPICS FOR PEGAWAI_HR ===")
import json
for s in ['sink-clickhouse-ms_pegawai_hr-1787123493291', 'sink-clickhouse-ms_pegawai_hr-1787123493292']:
    cfg = json.loads(subprocess.check_output(f"curl -s http://127.0.0.1:8083/connectors/{s}/config", shell=True, text=True))
    print(f"{s}:")
    print(f"  topics: {cfg.get('topics')}")

print("\n=== 5. CHECK SCHEDULE 'BPI -> Insert Pegawai HR / Periode' ===")
conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()
cur_meta.execute("""
    SELECT s.id, s.name, s.cron_expression, s.is_active, t.custom_query_source, t.custom_query_target
    FROM sch_sync.schedules s
    JOIN sch_sync.templates t ON s.template_id = t.id
    WHERE s.name = 'BPI -> Insert Pegawai HR / Periode';
""")
for r in cur_meta.fetchall():
    print(f"Schedule: {r[1]} | Cron: {r[2]} | Active: {r[3]}")
    print(f"Template Source Query:\n{r[4]}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)
