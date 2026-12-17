import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

for t, d in [('trh_penjualan', 'tgl_fak_jl'), ('trd_penjualan', 'tgl_ord_jl'), ('trm_harga_pokok_tran', 'tgl_acc')]:
    res = run_ch(f"SELECT min(toYear({d})), max(toYear({d})) FROM dw_erp.v_{t} WHERE kode_perusahaan = 'P201'")
    print(f"{t}: {res}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
