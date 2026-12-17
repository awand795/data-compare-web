import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

# Check branches of the 181 employees in Postgres
cmd_pg = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c "
SELECT DISTINCT x.kode_cabang_hr 
FROM sch_erp_hr.mhs_pegawai_hr x
WHERE x.nip NOT IN (
    -- get from CH
    ''
);
" """

# Let's inspect the 181 missing employees' kode_cabang_hr
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT x.kode_cabang_hr, count(*) 
FROM sch_erp_hr.mhs_pegawai_hr x
GROUP BY x.kode_cabang_hr;
" """
out, _ = run_ssh(cmd)
print("Postgres cabang_hr breakdown in mhs_pegawai_hr:\n", out)

# Check Clickhouse cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang_hr
cmd_ch_cab = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT kode_cabang_hr, kode_cabang_erp, is_deleted 
FROM dw_erp.cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang_hr 
ORDER BY kode_cabang_hr;
" """
out_ch_cab, _ = run_ssh(cmd_ch_cab)
print("ClickHouse cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang_hr:\n", out_ch_cab)

# Check ClickHouse raw cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr count
cmd_raw_pgw = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT count(), uniqExact(nip) 
FROM dw_erp.cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr;
" """
out_raw_pgw, _ = run_ssh(cmd_raw_pgw)
print("ClickHouse raw cdc table cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr count:\n", out_raw_pgw)
