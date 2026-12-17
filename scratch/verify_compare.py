import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

# Run Source Compare Query for MS-LANGGANAN
cmd_src = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c "
SELECT 'MS-LANGGANAN' AS kode_data, count(1) AS total FROM sch_erp_system.mhs_langganan;
" """
out_src, _ = run_ssh(cmd_src)

# Run Target Compare Query for MS-LANGGANAN
cmd_tgt = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT 'MS-LANGGANAN' AS kode_data, count(1) AS total FROM dw_erp.v_ms_langganan WHERE kode_perusahaan = 'P001';
" """
out_tgt, _ = run_ssh(cmd_tgt)

print("SOURCE (PostgreSQL SSI):", out_src.strip())
print("TARGET (ClickHouse DW):", out_tgt.strip())
if out_src.strip() == out_tgt.strip().replace("\t", "|"):
    print("STATUS: MATCH! PERFECT!")
else:
    print("STATUS: DIFFERENT")
