import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def q_ch(sql):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--database", "dw_erp", "--query", sql], capture_output=True, text=True)
    return p.stdout.strip()

print("=== CHECK HOBPI IN ALL CABANG_HR TABLES IN CH ===")
for t in [
    "cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang_hr",
    "cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr",
    "cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_cabang_hr"
]:
    print(f"--- {t} ---")
    print(q_ch(f"SELECT kode_cabang_hr, kode_cabang_erp, nama_cabang_hr FROM dw_erp.{t} WHERE kode_cabang_hr LIKE '%BPI%' OR kode_cabang_erp LIKE '%BPI%';"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
