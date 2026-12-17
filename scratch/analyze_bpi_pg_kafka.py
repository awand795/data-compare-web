import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2, subprocess

# 1. Connect to BPI Postgres
conn_bpi = psycopg2.connect(
    host="ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    port=8832, dbname="bpidarkoerp", user="dbadmin", password="SsiJakarta"
)
cur_bpi = conn_bpi.cursor()

print("=== 1. BPI sch_erp_hr.mhs_pegawai_hr PLAIN COUNT ===")
cur_bpi.execute("SELECT count(1) FROM sch_erp_hr.mhs_pegawai_hr;")
print("Total rows in mhs_pegawai_hr:", cur_bpi.fetchone()[0])

cur_bpi.execute("SELECT count(1) FROM sch_erp_hr.mhs_pegawai_hr WHERE kode_perusahaan = 'P011';")
print("Total rows with kode_perusahaan='P011':", cur_bpi.fetchone()[0])

print("\n=== 2. BPI mhs_pegawai_hr JOIN mhs_cabang_hr ===")
cur_bpi.execute("""
    SELECT 
        COUNT(*) as total_rows,
        COUNT(z.kode_cabang_hr) as matched_cabang_hr,
        COUNT(*) - COUNT(z.kode_cabang_hr) as unmatched_cabang_hr
    FROM sch_erp_hr.mhs_pegawai_hr x
    LEFT JOIN sch_erp_hr.mhs_cabang_hr z ON x.kode_cabang_hr = z.kode_cabang_hr;
""")
print("Join result:", cur_bpi.fetchone())

print("\n=== 3. UNMATCHED kode_cabang_hr IN BPI ===")
cur_bpi.execute("""
    SELECT x.kode_cabang_hr, z.kode_cabang_hr, COUNT(*)
    FROM sch_erp_hr.mhs_pegawai_hr x
    LEFT JOIN sch_erp_hr.mhs_cabang_hr z ON x.kode_cabang_hr = z.kode_cabang_hr
    GROUP BY x.kode_cabang_hr, z.kode_cabang_hr;
""")
for r in cur_bpi.fetchall():
    print(r)

print("\n=== 4. LIST ALL ROWS IN BPI mhs_pegawai_hr ===")
cur_bpi.execute("""
    SELECT x.nip, x.nama_pegawai, x.kode_cabang_hr, z.kode_cabang_erp, x.kode_perusahaan
    FROM sch_erp_hr.mhs_pegawai_hr x
    LEFT JOIN sch_erp_hr.mhs_cabang_hr z ON x.kode_cabang_hr = z.kode_cabang_hr;
""")
for r in cur_bpi.fetchall():
    print(r)

print("\n=== 5. CHECK KAFKA MESSAGES IN cdc_p011_bpi_erp_sch_erp_hr_mhs_pegawai_hr ===")
k_cmd = "/opt/kafka_2.13-3.7.1/bin/kafka-console-consumer.sh --bootstrap-server 127.0.0.1:9092 --topic cdc_p011_bpi_erp_sch_erp_hr_mhs_pegawai_hr --from-beginning --max-messages 5 --timeout-ms 5000"
p = subprocess.run(k_cmd, shell=True, capture_output=True, text=True)
print("Consumer stdout len:", len(p.stdout))
if p.stdout:
    print("Sample message:", p.stdout[:500])
else:
    print("Consumer stderr:", p.stderr)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
with open("scratch/bpi_test_result.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print(res.stdout[:3500])
