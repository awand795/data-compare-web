import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script = """
python3 -c "
import subprocess

def run(cmd):
    return subprocess.check_output(cmd, shell=True, text=True).strip()

orders = [
    ('SO12G0226002892', 'FJ12G022600002798'),
    ('SO12G0226002928', 'FJ12G022600002810'),
    ('SO12R0226004341', 'FJ12R022600004324'),
    ('SO12R0226004356', 'FJ12R022600004339'),
    ('SO14R0126005607', 'FJ14R012600008327'),
    ('SO14R0226003846', 'FJ14R022600004534'),
]

for ord_no, proc_no in orders:
    pg_h = run(f'''PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c \\\"SELECT count(1) FROM sch_erp_inventory.trh_penjualan WHERE no_ord_jl = '{ord_no}' AND no_proses_jl = '{proc_no}';\\\" ''')
    pg_d = run(f'''PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c \\\"SELECT count(1) FROM sch_erp_inventory.trd_penjualan WHERE no_ord_jl = '{ord_no}' AND no_proses_jl = '{proc_no}';\\\" ''')
    ch_d = run(f'''clickhouse-client --password 'click!EnergyData@202608' --query \\\"SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' AND no_ord_jl = '{ord_no}' AND no_proses_jl = '{proc_no}';\\\" ''')
    print(f'{ord_no} / {proc_no}: PG header={pg_h}, PG detail={pg_d}, CH detail={ch_d}')
"
"""

out, err = run_ssh(script)
print(out)
if err:
    print("ERR:", err)
