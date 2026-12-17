import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

ord = 'SO12G0226002943'
print(f"CH trh_penjualan for {ord}:")
print(run_ch(f"SELECT no_ord_jl, no_proses_jl, no_fak_jl, is_deleted, version, sync_dt FROM trh_penjualan FINAL WHERE kode_perusahaan = 'P201' AND no_ord_jl = '{ord}' FORMAT TabSeparatedWithNames"))

print(f"\nCH trd_penjualan for {ord}:")
print(run_ch(f"SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual, is_deleted, version, sync_dt FROM trd_penjualan FINAL WHERE kode_perusahaan = 'P201' AND no_ord_jl = '{ord}' FORMAT TabSeparatedWithNames"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
