import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script = """
import psycopg2
import subprocess

conn = psycopg2.connect(host='127.0.0.1', port=38689, user='dbadmin', password='MknJakarta', dbname='mkndarkoerp')
cur = conn.cursor()

# Get P003 NIPs from MKN Postgres
cur.execute("SELECT nip, nama_pegawai, kode_cabang_hr, input_dt, update_dt FROM sch_erp_hr.mhs_pegawai_hr WHERE kode_perusahaan = 'P003'")
pg_rows = {r[0]: r for r in cur.fetchall()}
print(f"MKN Postgres P003 count: {len(pg_rows)}")

# Get P003 NIPs from ClickHouse
res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", 
                      "SELECT nip FROM dw_erp.ms_pegawai_hr FINAL WHERE kode_perusahaan = 'P003' AND is_deleted = 0 FORMAT TabSeparated"],
                     capture_output=True, text=True)
ch_nips = set(line.strip() for line in res.stdout.strip().split('\\n') if line.strip())
print(f"ClickHouse P003 count: {len(ch_nips)}")

missing_in_ch = [pg_rows[nip] for nip in pg_rows if nip not in ch_nips]
print(f"Missing in ClickHouse count: {len(missing_in_ch)}")
print("\\n=== THE 2 MISSING ROWS ===")
for r in missing_in_ch:
    print(" ", r)
"""

run_ssh("cat << 'EOF' > /tmp/find_mkn_missing_pegawai.py\n" + script + "\nEOF")
out, err = run_ssh("python3 /tmp/find_mkn_missing_pegawai.py")
print(out)
if err: print("Err:", err)
