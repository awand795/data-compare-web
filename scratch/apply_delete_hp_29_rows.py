import subprocess

script = """
import subprocess

def run_ch(q):
    res = subprocess.run(['clickhouse-client', '--password', 'click!EnergyData@202608', '--query', q], capture_output=True, text=True)
    if res.returncode != 0:
        raise Exception(f'CH Error: {res.stderr}')
    return res.stdout.strip()

def run_pg(q):
    return subprocess.check_output(f'''PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c "{q}" ''', shell=True, text=True).strip()

items = [
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005428', '', '14G01', '16700K81N00'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005428', '', '14G01', '91202K50T01'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005428', '', '14G01', '91202KVB901'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '06141KWB505'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '11100K0JN00'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '12100K03H10'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '1210AK59A10'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '12209K56N01'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '1220AK59A10'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '12391K25601'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '131A2K81P00'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '1455AKTL6B0'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '16450K25901'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '16450KVBS51'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '16700K46N02'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '16700K59A71'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '16700K81N00'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '16700K81N01'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '17220K2SN00'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '19200KWN901'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '19217MAL300'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '22535K44V00'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '91201K44V01'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '91202K0JN01'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '91202K50T01'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '91202KVB901'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '91208KWB601'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005440', '', '14G01', '91255KGH901'),
    ('PINDAH-GUDANG-KELUAR', 'MPG14G0126005493', '', '14G01', '91202KVB901'),
]

print('=== BEFORE ===')
pg_cnt = run_pg('SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran a WHERE EXTRACT(YEAR FROM a.tgl_acc) >= 2023;')
ch_cnt = run_ch("SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'")
print(f'PG: {pg_cnt}, CH: {ch_cnt}, Diff: {int(ch_cnt) - int(pg_cnt)}')

cols_raw = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trm_harga_pokok_tran' AND name NOT IN ('version', 'is_deleted', 'sync_dt') FORMAT TabSeparated")
cols = [c.strip() for c in cols_raw.splitlines() if c.strip()]
col_str = ', '.join([f'`{c}`' for c in cols])

conds = ' OR '.join([f"(kode_tran = '{k}' AND no_tran = '{t}' AND no_ref = '{r}' AND kode_cabang = '{c}' AND kode_barang = '{b}')" for k, t, r, c, b in items])

q_tombstone = f\"\"\"
INSERT INTO dw_erp.trm_harga_pokok_tran ({col_str}, version, is_deleted)
SELECT {col_str}, 9999999999999999, 1
FROM dw_erp.trm_harga_pokok_tran FINAL
WHERE kode_perusahaan = 'P201' 
  AND ({conds})
  AND is_deleted = 0;
\"\"\"

print('Inserting tombstones for 29 excess rows in trm_harga_pokok_tran...')
run_ch(q_tombstone)
print('Tombstones inserted.')

print('Optimizing table dw_erp.trm_harga_pokok_tran...')
run_ch('OPTIMIZE TABLE dw_erp.trm_harga_pokok_tran FINAL;')
print('Optimize done.')

print('=== AFTER ===')
pg_cnt_after = run_pg('SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran a WHERE EXTRACT(YEAR FROM a.tgl_acc) >= 2023;')
ch_cnt_after = run_ch("SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'")
print(f'PG: {pg_cnt_after}, CH: {ch_cnt_after}')

diff = int(ch_cnt_after) - int(pg_cnt_after)
print(f'Final Difference: {diff}')
if diff == 0:
    print('SUCCESS: Both databases are now perfectly in sync!')
else:
    print('WARNING: Difference remains:', diff)
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/apply_delete_hp_29.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/apply_delete_hp_29.py && rm -f /tmp/apply_delete_hp_29.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("ERR:", res.stderr)
