import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

print("==================================================")
print("=== INVESTIGATING MS-LANGGANAN ===")
print("==================================================")

# 1. Plain count on SSI PostgreSQL sch_erp_system.mhs_langganan
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "SELECT COUNT(*) as plain_count FROM sch_erp_system.mhs_langganan;" """
out, _ = run_ssh(cmd)
print("1. Plain count mhs_langganan in SSI PG:\n", out.strip())

# 2. Pipeline query count in SSI PostgreSQL
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
WITH q_perusahaan AS (
SELECT nilai1 AS kode_perusahaan 
  FROM sch_erp_system.mhd_lookup 
 WHERE kode_group_lookup = 'ERP-PARAMETER' AND kode_lookup = 'COMPANY-ID'
)
SELECT COUNT(*) as pipeline_count
  FROM sch_erp_system.mhs_langganan x
  		CROSS JOIN q_perusahaan y;
" """
out, _ = run_ssh(cmd)
print("2. Pipeline query count in SSI PG:\n", out.strip())

# 3. Check mhd_lookup value for COMPANY-ID in SSI PG
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT kode_group_lookup, kode_lookup, nilai1 
FROM sch_erp_system.mhd_lookup 
WHERE kode_group_lookup = 'ERP-PARAMETER' AND kode_lookup = 'COMPANY-ID';
" """
out, _ = run_ssh(cmd)
print("3. COMPANY-ID in SSI mhd_lookup:\n", out.strip())

# 4. Count in ClickHouse
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_ms_langganan WHERE kode_perusahaan = 'P001';" """
out, _ = run_ssh(cmd)
print("4. ClickHouse v_ms_langganan (P001):\n", out.strip())

cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT 
    count() as raw_count,
    countIf(is_deleted=0) as active_count,
    countIf(is_deleted=1) as deleted_count,
    uniqExact(kode_langganan) as unique_langganan
FROM dw_erp.ms_langganan WHERE kode_perusahaan = 'P001';
" """
out, _ = run_ssh(cmd)
print("5. ClickHouse raw ms_langganan (P001):\n", out.strip())

cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan = 'P001' AND is_deleted = 0;" """
out, _ = run_ssh(cmd)
print("6. ClickHouse ms_langganan FINAL (P001, is_deleted=0):\n", out.strip())
