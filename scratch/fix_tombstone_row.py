import subprocess

remote_code = r'''import subprocess, psycopg2, time

def run_ch(q):
    # Pass via stdin to clickhouse-client to avoid any shell escaping issues
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--database", "dw_erp", "--multiquery"], input=q, capture_output=True, text=True)
    if p.returncode != 0:
        raise Exception(f"CH Error: {p.stderr}")
    return p.stdout.strip()

# 1. Delete old row with is_deleted=1
run_ch("ALTER TABLE dw_erp.trm_harga_pokok_tran DELETE WHERE kode_perusahaan = 'P201' AND no_tran = 'MPG14G0126005440' AND kode_barang = '16700K46N02';")
time.sleep(2)

# 2. Insert fresh row from PG
conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

cols_raw = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trm_harga_pokok_tran' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TabSeparated;")
cols_ch = set(c.strip() for c in cols_raw.splitlines() if c.strip())

cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = 'sch_erp_inventory' AND table_name = 'trm_harga_pokok_tran';")
cols_pg = [r[0] for r in cur.fetchall()]
cols = [c for c in cols_pg if c in cols_ch]

cur.execute(f"SELECT {', '.join(cols)} FROM sch_erp_inventory.trm_harga_pokok_tran WHERE no_tran = 'MPG14G0126005440' AND kode_barang = '16700K46N02'")
r = cur.fetchone()

row_vals = ["'P201'"]
for val in r:
    if val is None:
        row_vals.append("NULL")
    elif isinstance(val, (int, float)):
        row_vals.append(str(val))
    elif isinstance(val, (str,)):
        escaped = val.replace('\\', '\\\\').replace("'", "\\'")
        row_vals.append(f"'{escaped}'")
    else:
        row_vals.append(f"'{str(val)}'")
row_vals.append(str(int(time.time() * 1000)))
row_vals.append("0")

ch_cols = "kode_perusahaan, " + ", ".join(cols) + ", version, is_deleted"
insert_sql = f"INSERT INTO dw_erp.trm_harga_pokok_tran ({ch_cols}) VALUES ({', '.join(row_vals)});"
run_ch(insert_sql)

run_ch("OPTIMIZE TABLE dw_erp.trm_harga_pokok_tran FINAL;")

print("Updated row in ClickHouse:")
print(run_ch("SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang, is_deleted, version FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201' AND no_tran = 'MPG14G0126005440' AND kode_barang = '16700K46N02' FORMAT TabSeparatedWithNames;"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
