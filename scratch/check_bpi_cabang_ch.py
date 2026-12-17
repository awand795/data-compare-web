import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def q_ch(sql):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--database", "dw_erp", "--query", sql], capture_output=True, text=True)
    return p.stdout.strip()

print("=== BPI CABANG IN v_ms_cabang ===")
print(q_ch("SELECT kode_perusahaan, kode_cabang, nama_cabang FROM dw_erp.v_ms_cabang WHERE kode_perusahaan='P011';"))

print("\n=== BPI IN mhd_lookup COMPANY-ID ===")
print(q_ch("SELECT * FROM dw_erp.v_mhd_lookup WHERE kode_perusahaan='P011' AND kode_lookup='COMPANY-ID';"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
