import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

# 1. Fetch ClickHouse kode_langganan
cmd_ch = """clickhouse-client --password 'click!EnergyData@202608' --query "SELECT kode_langganan FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan = 'P001' AND is_deleted = 0 FORMAT TabSeparated;" """
out_ch, _ = run_ssh(cmd_ch)
ch_kodes = set(line.strip() for line in out_ch.strip().split("\n") if line.strip())
print(f"ClickHouse has {len(ch_kodes)} unique kode_langganan.")

# 2. Fetch Postgres kode_langganan
cmd_pg = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c "SELECT kode_langganan, nama_langganan, input_dt, update_dt FROM sch_erp_system.mhs_langganan;" """
out_pg, _ = run_ssh(cmd_pg)
pg_rows = {}
for line in out_pg.strip().split("\n"):
    if line.strip():
        parts = line.split("|")
        pg_rows[parts[0]] = parts

print(f"PostgreSQL has {len(pg_rows)} rows.")

missing_in_ch = [pg_rows[k] for k in pg_rows if k not in ch_kodes]
extra_in_ch = [k for k in ch_kodes if k not in pg_rows]

print(f"Missing in ClickHouse: {len(missing_in_ch)}")
print(f"Extra in ClickHouse: {len(extra_in_ch)}")

print("\n=== THE MISSING ROWS ===")
for r in missing_in_ch:
    print(r)
