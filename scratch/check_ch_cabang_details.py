import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("=== SHOW TABLES LIKE %cabang% IN dw_erp ===")
print(run_ch("SHOW TABLES LIKE '%cabang%'"))

print("\n=== v_ms_cabang DEFINITION ===")
print(run_ch("SHOW CREATE TABLE v_ms_cabang FORMAT TabSeparated"))

print("\n=== ROWS IN v_ms_cabang FOR P001 ===")
print(run_ch("SELECT kode_perusahaan, kode_cabang, nama_cabang FROM v_ms_cabang WHERE kode_perusahaan = 'P001' FORMAT TabSeparatedWithNames"))

print("\n=== ROWS IN ms_cabang UNDERLYING TABLE FOR P001 ===")
try:
    print(run_ch("SELECT kode_perusahaan, kode_cabang, nama_cabang FROM ms_cabang WHERE kode_perusahaan = 'P001' FORMAT TabSeparatedWithNames"))
except Exception as e:
    print("ms_cabang query err:", e)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
