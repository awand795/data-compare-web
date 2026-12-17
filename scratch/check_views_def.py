import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("=== v_trh_penjualan DEFINITION ===")
print(run_ch("SHOW CREATE TABLE v_trh_penjualan FORMAT TabSeparated"))

print("\n=== v_trd_penjualan DEFINITION ===")
print(run_ch("SHOW CREATE TABLE v_trd_penjualan FORMAT TabSeparated"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
