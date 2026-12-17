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

dates = ['2026-09-08', '2026-09-12', '2026-09-13', '2026-09-14']
dates_sql = \\",\\".join(f\\\"'{d}'\\\" for d in dates)

pg_cmd = f'''PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c \\"
SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual, tgl_ord_jl
FROM sch_erp_inventory.trd_penjualan
WHERE tgl_ord_jl IN ({dates_sql});
\\" '''

ch_cmd = f'''clickhouse-client --password 'click!EnergyData@202608' --query \\"
SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual, tgl_ord_jl
FROM dw_erp.v_trd_penjualan
WHERE kode_perusahaan = 'P201' AND tgl_ord_jl IN ({dates_sql});
\\" '''

pg_out = run(pg_cmd)
ch_out = run(ch_cmd)

pg_rows = {}
for line in pg_out.splitlines():
    if '|' in line:
        parts = line.split('|')
        key = (parts[0], parts[1], parts[2], parts[3])
        pg_rows[key] = parts[4]

ch_rows = {}
for line in ch_out.splitlines():
    if '\\t' in line:
        parts = line.split('\\t')
        key = (parts[0], parts[1], parts[2], parts[3])
        ch_rows[key] = parts[4]

excess_keys = set(ch_rows.keys()) - set(pg_rows.keys())
print(f'Total excess keys in CH: {len(excess_keys)}')
for k in sorted(excess_keys):
    print(f'EXCESS: {k} (Date: {ch_rows[k]})')

missing_keys = set(pg_rows.keys()) - set(ch_rows.keys())
print(f'Total missing keys in CH: {len(missing_keys)}')
for k in sorted(missing_keys):
    print(f'MISSING: {k} (Date: {pg_rows[k]})')
"
"""

out, err = run_ssh(script_remote)
print(out)
if err:
    print("ERR:", err)
