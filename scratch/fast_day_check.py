import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script_remote = """
python3 -c "
import subprocess

def run(cmd):
    return subprocess.check_output(cmd, shell=True, text=True).strip()

pg_out = run('''PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c \\"SELECT tgl_ord_jl, count(1) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) = 2026 AND EXTRACT(MONTH FROM tgl_ord_jl) = 9 GROUP BY tgl_ord_jl ORDER BY tgl_ord_jl;\\" ''')

ch_out = run('''clickhouse-client --password 'click!EnergyData@202608' --query \\"SELECT tgl_ord_jl, count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' AND toYear(tgl_ord_jl) = 2026 AND toMonth(tgl_ord_jl) = 9 GROUP BY tgl_ord_jl ORDER BY tgl_ord_jl;\\" ''')

pg_counts = dict(line.split('|') for line in pg_out.splitlines() if '|' in line)
ch_counts = dict(line.split('\\t') for line in ch_out.splitlines() if '\\t' in line)

all_dates = sorted(set(pg_counts.keys()) | set(ch_counts.keys()))
for d in all_dates:
    p = int(pg_counts.get(d, 0))
    c = int(ch_counts.get(d, 0))
    diff = c - p
    if diff != 0:
        print(f'DIFF: {d} -> PG: {p}, CH: {c}, Diff: {diff}')
    else:
        print(f'OK  : {d} -> {p}')
"
"""

out, err = run_ssh(script_remote)
print(out)
if err:
    print("ERR:", err)
