import subprocess

remote_code = r'''import psycopg2, urllib.request, base64

CH_PASS = "click!EnergyData@202608"

def query_ch(sql):
    url = "http://127.0.0.1:8123/?database=dw_erp"
    req = urllib.request.Request(url, data=sql.encode("utf-8"), method="POST")
    auth = base64.b64encode(f"default:{CH_PASS}".encode("utf-8")).decode("utf-8")
    req.add_header("Authorization", "Basic " + auth)
    with urllib.request.urlopen(req) as resp:
        return resp.read().decode("utf-8")

conn_pg = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur_pg = conn_pg.cursor()

tables = [
    ("trd_pemindahan_barang", "sch_erp_gudang"),
    ("trh_pemindahan_barang", "sch_erp_gudang"),
    ("trd_penjualan", "sch_erp_inventory"),
    ("trh_penjualan", "sch_erp_inventory"),
    ("trm_harga_pokok_tran", "sch_erp_inventory")
]

for tbl, schema in tables:
    cols_raw = query_ch(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TabSeparated").strip()
    cols = [c.strip() for c in cols_raw.splitlines() if c.strip()]
    
    # Check if all cols exist in PG
    test_sql = f"SELECT {', '.join(cols)} FROM {schema}.{tbl} LIMIT 1;"
    try:
        cur_pg.execute(test_sql)
        print(f"[{tbl}] Columns match PG! Total cols: {len(cols)}")
    except Exception as e:
        print(f"[{tbl}] Error with cols: {e}")
        conn_pg.rollback()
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
