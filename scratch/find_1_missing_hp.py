import subprocess

remote_code = r'''import psycopg2, subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

pks = ["kode_tran", "no_tran", "no_ref", "kode_cabang", "kode_barang"]
pk_cols_pg = ", ".join([f"COALESCE({col}::text, '')" for col in pks])
pk_cols_ch = ", ".join([f"toString({col})" for col in pks])

# Check month 2026-09
cur.execute(f"SELECT concat_ws('||', {pk_cols_pg}) FROM sch_erp_inventory.trm_harga_pokok_tran WHERE EXTRACT(YEAR FROM tgl_acc) = 2026 AND EXTRACT(MONTH FROM tgl_acc) = 9")
pg_keys = set(r[0] for r in cur.fetchall())

ch_raw = run_ch(f"SELECT concat_ws('||', {pk_cols_ch}) FROM dw_erp.trm_harga_pokok_tran FINAL WHERE is_deleted=0 AND kode_perusahaan='P201' AND toYear(tgl_acc) = 2026 AND toMonth(tgl_acc) = 9 FORMAT TabSeparated")
ch_keys = set(k for k in ch_raw.splitlines() if k)

missing = pg_keys - ch_keys
print("Missing in CH:", missing)
if missing:
    k = list(missing)[0]
    parts = k.split('||')
    print("Parts:", parts)
    cur.execute(f"SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang, tgl_acc FROM sch_erp_inventory.trm_harga_pokok_tran WHERE kode_tran = '{parts[0]}' AND no_tran = '{parts[1]}' AND no_ref = '{parts[2]}' AND kode_cabang = '{parts[3]}' AND kode_barang = '{parts[4]}'")
    print("PG row:", cur.fetchall())
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
import sys
sys.stdout.reconfigure(encoding='utf-8')
print("STDOUT:\n", res.stdout)
