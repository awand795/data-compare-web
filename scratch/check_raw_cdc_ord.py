import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("Check FJ12G022600002828 in raw CDC table:")
print(run_ch("SELECT no_ord_jl, no_proses_jl, no_fak_jl, is_deleted, version, sync_dt FROM cdc_p201_mbi_erp_pos_sch_erp_inventory_trh_penjualan WHERE no_ord_jl = 'SO12G0226002943' FORMAT TabSeparatedWithNames"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
