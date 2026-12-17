import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script = """
import psycopg2
import subprocess
import json

# 1. Connect to Postgres MBI
conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

# Get PG keys for trd_pemindahan_barang
print("Fetching PG trd_pemindahan_barang...")
cur.execute("SELECT no_tran, kode_barang FROM sch_erp_gudang.trd_pemindahan_barang WHERE EXTRACT(YEAR FROM input_dt) >= 2023")
pg_keys = set(cur.fetchall())
print("PG keys count:", len(pg_keys))

# Get CH keys
print("Fetching CH trd_pemindahan_barang...")
res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", 
                      "SELECT no_tran, kode_barang FROM dw_erp.trd_pemindahan_barang FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 FORMAT TabSeparated"],
                     capture_output=True, text=True)
ch_keys = set()
for line in res.stdout.strip().split('\\n'):
    if line.strip():
        parts = line.split('\\t')
        if len(parts) == 2:
            ch_keys.add((parts[0], parts[1]))
print("CH keys count:", len(ch_keys))

extra_in_ch = ch_keys - pg_keys
print("EXACT EXTRA IN CH:", len(extra_in_ch))
for k in list(extra_in_ch)[:20]:
    print("  Extra key:", k)

missing_in_ch = pg_keys - ch_keys
print("EXACT MISSING IN CH:", len(missing_in_ch))
for k in list(missing_in_ch)[:20]:
    print("  Missing key:", k)

# Check if these extra keys exist in PG with year < 2023 or were deleted
if extra_in_ch:
    sample_no_trans = tuple(set(k[0] for k in extra_in_ch))[:10]
    cur.execute(f"SELECT no_tran, kode_barang, input_dt FROM sch_erp_gudang.trd_pemindahan_barang WHERE no_tran IN %s", (sample_no_trans,))
    pg_found = cur.fetchall()
    print("Found in PG (any year?):", pg_found)
"""

# write script to /tmp/find_extra.py on server and run
run_ssh("cat << 'EOF' > /tmp/find_extra.py\n" + script + "\nEOF")
out, err = run_ssh("python3 /tmp/find_extra.py")
print(out)
if err: print("Err:", err)
