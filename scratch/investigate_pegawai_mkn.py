import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== 1. dw_erp.ms_pegawai_hr by kode_perusahaan ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT kode_perusahaan, count(), uniqExact(nip) 
FROM dw_erp.ms_pegawai_hr 
GROUP BY kode_perusahaan;
" """
out, _ = run_ssh(cmd)
print(out)

print("=== 2. Check if those 181 MKN nips exist anywhere in dw_erp.ms_pegawai_hr ===")
cmd2 = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT kode_perusahaan, count() 
FROM dw_erp.ms_pegawai_hr 
WHERE nip LIKE '%MKN%' 
GROUP BY kode_perusahaan;
" """
out2, _ = run_ssh(cmd2)
print("MKN nips in ms_pegawai_hr:", out2)

print("=== 3. Check raw table cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr columns & sample ===")
cmd3 = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT nip, kode_cabang_hr, kode_perusahaan 
FROM dw_erp.cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr 
WHERE nip LIKE '%MKN%' 
LIMIT 5;
" """
out3, _ = run_ssh(cmd3)
print("Raw cdc sample for MKN in SSI raw table:\n", out3)

print("=== 4. Test the MV query manually in ClickHouse ===")
cmd4 = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT count() 
FROM dw_erp.cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr AS x
INNER JOIN
(
    SELECT *
    FROM dw_erp.cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang_hr
    WHERE is_deleted = 0
) AS z ON x.kode_cabang_hr = z.kode_cabang_hr
WHERE x.nip IS NOT NULL;
" """
out4, _ = run_ssh(cmd4)
print("Test MV query count:\n", out4)
