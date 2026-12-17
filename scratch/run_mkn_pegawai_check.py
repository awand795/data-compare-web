import subprocess

script = """
import psycopg2
import subprocess

# Port 38689 or direct RDS
try:
    conn = psycopg2.connect(host='127.0.0.1', port=38689, user='dbadmin', password='MknJakarta', dbname='mkndarkoerp')
except:
    conn = psycopg2.connect(host='mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', port=8832, user='dbadmin', password='MknJakarta', dbname='mkndarkoerp')
cur = conn.cursor()

# 1. Get P003 NIPs from MKN Postgres
cur.execute("SELECT nip, nama_pegawai, kode_cabang_hr, input_dt, update_dt FROM sch_erp_hr.mhs_pegawai_hr WHERE kode_perusahaan = 'P003'")
pg_rows = {r[0]: r for r in cur.fetchall()}
print(f"MKN Postgres (WHERE kode_perusahaan = 'P003') count: {len(pg_rows)}")

# 2. Get P003 NIPs from ClickHouse
res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", 
                      "SELECT nip FROM dw_erp.v_ms_pegawai_hr WHERE kode_perusahaan = 'P003' FORMAT TabSeparated"],
                     capture_output=True, text=True)
ch_nips = set(line.strip() for line in res.stdout.strip().split('\\n') if line.strip())
print(f"ClickHouse (dw_erp.v_ms_pegawai_hr P003) count: {len(ch_nips)}")

missing_in_ch = [pg_rows[nip] for nip in pg_rows if nip not in ch_nips]
print(f"Missing in ClickHouse count: {len(missing_in_ch)}")
print("\\n=== THE MISSING ROWS ===")
for r in missing_in_ch:
    print(" ", r)

# Also check underlying table
res2 = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", 
                      "SELECT nip, is_deleted FROM dw_erp.ms_pegawai_hr FINAL WHERE kode_perusahaan = 'P003' FORMAT TabSeparated"],
                     capture_output=True, text=True)
print(f"ClickHouse dw_erp.ms_pegawai_hr rows: {len([l for l in res2.stdout.splitlines() if l.strip()])}")
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/check_missing_mkn_pegawai.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/check_missing_mkn_pegawai.py && rm -f /tmp/check_missing_mkn_pegawai.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("ERR:", res.stderr)
