import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== ClickHouse ms_pegawai_hr checks ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT 
    count() as total_raw,
    countIf(is_deleted = 0) as active_raw,
    countIf(is_deleted = 1) as deleted_raw,
    uniqExact(nip) as unique_nip
FROM dw_erp.ms_pegawai_hr
WHERE kode_perusahaan = 'P001';
" """
out, _ = run_ssh(cmd)
print("Raw table:", out.strip())

cmd2 = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT 
    count() as final_total,
    uniqExact(nip) as final_unique_nip
FROM dw_erp.ms_pegawai_hr FINAL
WHERE kode_perusahaan = 'P001';
" """
out2, _ = run_ssh(cmd2)
print("FINAL table:", out2.strip())
