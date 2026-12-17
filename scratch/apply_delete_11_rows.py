import subprocess

script = """import subprocess

def run_ch(q):
    res = subprocess.run(['clickhouse-client', '--password', 'click!EnergyData@202608', '--query', q], capture_output=True, text=True)
    if res.returncode != 0:
        raise Exception(f'CH Error: {res.stderr}')
    return res.stdout.strip()

def run_pg(q):
    return subprocess.check_output(f'''PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c "{q}" ''', shell=True, text=True).strip()

items = [
    ('SO12G0226002892', 'FJ12G022600002798', '2021503056019', '01'),
    ('SO12G0226002892', 'FJ12G022600002798', '2021504074012', '01'),
    ('SO12G0226002892', 'FJ12G022600002798', '2022104056019', '01'),
    ('SO12G0226002928', 'FJ12G022600002810', '12251KVY901', '01'),
    ('SO12G0226002928', 'FJ12G022600002810', '12391KZR600', '01'),
    ('SO12G0226002928', 'FJ12G022600002810', '52400K81N11', '01'),
    ('SO12R0226004341', 'FJ12R022600004324', '23411K81N00', '01'),
    ('SO12R0226004341', 'FJ12R022600004324', '23421K1AN80', '01'),
    ('SO12R0226004356', 'FJ12R022600004339', 'SHAX7-08L', '01'),
    ('SO14R0126005607', 'FJ14R012600008327', '35141K59A71', '01'),
    ('SO14R0226003846', 'FJ14R022600004534', '22204KWB603', '01'),
]

print('=== BEFORE ===')
pg_cnt = run_pg('SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_ord_jl) >= 2023;')
ch_cnt = run_ch("SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201'")
print(f'PG: {pg_cnt}, CH: {ch_cnt}')

cols_raw = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trd_penjualan' AND name NOT IN ('version', 'is_deleted', 'sync_dt') FORMAT TabSeparated")
cols = [c.strip() for c in cols_raw.splitlines() if c.strip()]
col_str = ', '.join([f'`{c}`' for c in cols])

conds = ' OR '.join([f"(no_ord_jl = '{o}' AND no_proses_jl = '{p}' AND kode_barang = '{b}' AND kode_status_jual = '{s}')" for o, p, b, s in items])

q_tombstone = f\"\"\"
INSERT INTO dw_erp.trd_penjualan ({col_str}, version, is_deleted)
SELECT {col_str}, 9999999999999999, 1
FROM dw_erp.trd_penjualan FINAL
WHERE kode_perusahaan = 'P201' 
  AND ({conds})
  AND is_deleted = 0;
\"\"\"

print('Inserting tombstones for 11 excess rows...')
run_ch(q_tombstone)
print('Tombstones inserted.')

print('Optimizing table dw_erp.trd_penjualan...')
run_ch('OPTIMIZE TABLE dw_erp.trd_penjualan FINAL;')
print('Optimize done.')

print('=== AFTER ===')
pg_cnt_after = run_pg('SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_ord_jl) >= 2023;')
ch_cnt_after = run_ch("SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201'")
print(f'PG: {pg_cnt_after}, CH: {ch_cnt_after}')

diff = int(ch_cnt_after) - int(pg_cnt_after)
print(f'Final Difference: {diff}')
if diff == 0:
    print('SUCCESS: Both databases are now perfectly in sync!')
else:
    print('WARNING: Difference remains:', diff)
"""

# Upload script via stdin to remote /tmp/apply_delete_11.py
upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/apply_delete_11.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

# Execute remote script
exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/apply_delete_11.py && rm -f /tmp/apply_delete_11.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("ERR:", res.stderr)
