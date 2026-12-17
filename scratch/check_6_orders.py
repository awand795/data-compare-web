import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

ords = ["SO12G0226002965", "SO12G0226002943", "SO12R0226004299", "SO12R0226004312", "SO12G0226002962", "SO12R0226004298"]
for o in ords:
    print(f"--- {o} in CH: ---")
    print(run_ch(f"SELECT no_ord_jl, no_proses_jl, no_fak_jl FROM v_trh_penjualan WHERE kode_perusahaan = 'P201' AND no_ord_jl = '{o}' FORMAT TabSeparated"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
