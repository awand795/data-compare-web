import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

print("==================================================")
print("=== INVESTIGATING MS-PEGAWAI-HR ===")
print("==================================================")

# 1. Plain count on mhs_pegawai_hr
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "SELECT COUNT(*) as plain_count FROM sch_erp_hr.mhs_pegawai_hr;" """
out, _ = run_ssh(cmd)
print("1. Plain count mhs_pegawai_hr:", out.strip())

# 2. Count with pipeline JOIN condition
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
WITH q_perusahaan AS (
SELECT nilai1 AS kode_perusahaan 
  FROM sch_erp_system.mhd_lookup 
 WHERE kode_group_lookup = 'ERP-PARAMETER' AND kode_lookup = 'COMPANY-ID'
)
SELECT COUNT(*) as pipeline_joined_count
  FROM sch_erp_hr.mhs_pegawai_hr x
  		 CROSS JOIN q_perusahaan y
		 JOIN sch_erp_hr.mhs_cabang_hr z ON x.kode_cabang_hr = z.kode_cabang_hr;
" """
out, _ = run_ssh(cmd)
print("2. Pipeline query count (with JOIN mhs_cabang_hr):", out.strip())

# 3. Why the drop? Let's check left join vs inner join
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT 
    COUNT(*) as total_rows,
    COUNT(z.kode_cabang_hr) as matched_cabang_hr,
    COUNT(*) - COUNT(z.kode_cabang_hr) as unmatched_cabang_hr
FROM sch_erp_hr.mhs_pegawai_hr x
LEFT JOIN sch_erp_hr.mhs_cabang_hr z ON x.kode_cabang_hr = z.kode_cabang_hr;
" """
out, _ = run_ssh(cmd)
print("3. Left join analysis for mhs_pegawai_hr:\n", out.strip())

# 4. Show sample of unmatched kode_cabang_hr in mhs_pegawai_hr
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT x.kode_cabang_hr, COUNT(*) as count
FROM sch_erp_hr.mhs_pegawai_hr x
LEFT JOIN sch_erp_hr.mhs_cabang_hr z ON x.kode_cabang_hr = z.kode_cabang_hr
WHERE z.kode_cabang_hr IS NULL
GROUP BY x.kode_cabang_hr;
" """
out, _ = run_ssh(cmd)
print("4. Unmatched kode_cabang_hr values in mhs_pegawai_hr:\n", out.strip())

# 5. Clickhouse count for v_ms_pegawai_hr
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_ms_pegawai_hr WHERE kode_perusahaan = 'P001';" """
out, _ = run_ssh(cmd)
print("5. ClickHouse v_ms_pegawai_hr (P001):", out.strip())
