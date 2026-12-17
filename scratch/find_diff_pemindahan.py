import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

# We can query ClickHouse for distinct no_tran in trd_pemindahan_barang
# Or let's check which no_tran in CH don't exist in PG
print("=== Checking trd_pemindahan_barang ===")
# Get list of (no_tran, kode_barang) from CH
cmd_ch = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT no_tran, kode_barang 
FROM dw_erp.trd_pemindahan_barang FINAL
WHERE kode_perusahaan = 'P201' AND is_deleted = 0
ORDER BY no_tran, kode_barang
FORMAT CSV;
" """
# Let's save CH keys to a file on server /tmp or stream
run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT no_tran, kode_barang FROM dw_erp.trd_pemindahan_barang FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 ORDER BY no_tran, kode_barang FORMAT CSV" > /tmp/ch_trd_pem.csv""")

# Dump PG keys to /tmp/pg_trd_pem.csv
cmd_pg = """PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c "
SELECT '\"' || no_tran || '\",\"' || kode_barang || '\"'
FROM sch_erp_gudang.trd_pemindahan_barang
WHERE EXTRACT(YEAR FROM input_dt) >= 2023;
" > /tmp/pg_trd_pem.csv"""
run_ssh(cmd_pg)

# Compare via comm or python on server
cmd_diff = """python3 -c "
with open('/tmp/ch_trd_pem.csv') as f:
    ch = set(line.strip() for line in f if line.strip())
with open('/tmp/pg_trd_pem.csv') as f:
    pg = set(line.strip() for line in f if line.strip())

diff_ch_extra = ch - pg
print('CH extra count:', len(diff_ch_extra))
for r in list(diff_ch_extra)[:10]:
    print('  extra:', r)

diff_pg_extra = pg - ch
print('PG extra count:', len(diff_pg_extra))
for r in list(diff_pg_extra)[:10]:
    print('  pg missing in ch:', r)
" """
out, err = run_ssh(cmd_diff)
print(out)
if err: print("Err:", err)
