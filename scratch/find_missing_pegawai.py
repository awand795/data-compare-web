import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

# Get NIPs from ClickHouse
cmd_ch = """clickhouse-client --password 'click!EnergyData@202608' --query "SELECT nip FROM dw_erp.ms_pegawai_hr WHERE kode_perusahaan = 'P001' FORMAT TabSeparated;" """
out_ch, _ = run_ssh(cmd_ch)
ch_nips = set(line.strip() for line in out_ch.strip().split("\n") if line.strip())
print(f"ClickHouse has {len(ch_nips)} NIPs.")

# Get NIPs and details from Postgres
cmd_pg = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c "SELECT nip, nama_pegawai, status_aktif, input_dt, update_dt FROM sch_erp_hr.mhs_pegawai_hr;" """
out_pg, _ = run_ssh(cmd_pg)
pg_rows = []
for line in out_pg.strip().split("\n"):
    if line.strip():
        parts = line.split("|")
        pg_rows.append(parts)

print(f"Postgres has {len(pg_rows)} rows.")
missing_in_ch = [r for r in pg_rows if r[0] not in ch_nips]
print(f"Missing in ClickHouse: {len(missing_in_ch)}")

print("\nSample missing rows (first 10):")
for r in missing_in_ch[:10]:
    print(r)

# Check date distribution of missing rows vs present rows
print("\nMin/Max dates of missing rows:")
missing_input_dts = [r[3] for r in missing_in_ch if len(r) > 3 and r[3]]
missing_update_dts = [r[4] for r in missing_in_ch if len(r) > 4 and r[4]]
print("Missing input_dt range:", min(missing_input_dts) if missing_input_dts else "None", "to", max(missing_input_dts) if missing_input_dts else "None")
print("Missing update_dt range:", min(missing_update_dts) if missing_update_dts else "None", "to", max(missing_update_dts) if missing_update_dts else "None")

# Check status_aktif of missing rows
active_count = sum(1 for r in missing_in_ch if len(r) > 2 and r[2] in ('t', 'true', '1'))
inactive_count = len(missing_in_ch) - active_count
print(f"Missing rows active: {active_count}, inactive: {inactive_count}")
