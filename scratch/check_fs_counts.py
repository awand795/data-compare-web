import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("MBI trh_penjualan FS vs non-FS in ClickHouse:")
print(run_ch("SELECT startsWith(no_proses_jl, 'FS') as is_fs, count() FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = 'P201' GROUP BY is_fs"))

print("\nMBI trd_penjualan FS vs non-FS in ClickHouse:")
print(run_ch("SELECT startsWith(no_proses_jl, 'FS') as is_fs, count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' GROUP BY is_fs"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
