import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess, psycopg2, os, time

CH_PASS = "click!EnergyData@202608"
PG_PORT = 35190
PG_USER = "dbadmin"
PG_PASS = "PosMedan"
PG_HOST = "127.0.0.1"

def query_ch(sql):
    p = subprocess.run(["clickhouse-client", "--password", CH_PASS, "--database", "dw_erp", "--multiquery"], input=sql, capture_output=True, text=True)
    if p.returncode != 0:
        raise Exception(f"CH Error: {p.stderr.strip()}")
    return p.stdout.strip()

print("=== CHECK POSTGRES CONNECTION TO MBI ===")
try:
    conn = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname="mbidarkopos", user=PG_USER, password=PG_PASS, connect_timeout=10)
    cur = conn.cursor()
    print("Postgres MBI Connected successfully!")
except Exception as e:
    print("Postgres MBI Connection Failed:", e)
    sys.exit(1)

# Check columns for trh_penjualan
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = 'sch_erp_inventory' AND table_name = 'trh_penjualan';")
cols_pg = [r[0] for r in cur.fetchall()]

cols_raw = query_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trh_penjualan' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TabSeparated;")
cols_ch = set(c.strip() for c in cols_raw.splitlines() if c.strip())

common_cols = [c for c in cols_pg if c in cols_ch]
print(f"Common cols count: {len(common_cols)}")
print(f"Sample cols: {common_cols[:10]}")

# Let's check the 4 tables in MBI:
tables = [
    {
        "table": "trd_pemindahan_barang",
        "schema": "sch_erp_gudang",
        "date_col": "input_dt",
        "pks": ["no_tran", "kode_barang"],
        "where": "EXTRACT(YEAR FROM input_dt) >= 2023"
    },
    {
        "table": "trd_penjualan",
        "schema": "sch_erp_inventory",
        "date_col": "tgl_ord_jl",
        "pks": ["no_ord_jl", "no_proses_jl", "kode_barang", "kode_status_jual"],
        "where": "EXTRACT(YEAR FROM tgl_ord_jl) >= 2023"
    },
    {
        "table": "trh_penjualan",
        "schema": "sch_erp_inventory",
        "date_col": "tgl_fak_jl",
        "pks": ["no_ord_jl", "no_proses_jl"],
        "where": "EXTRACT(YEAR FROM tgl_fak_jl) >= 2023"
    },
    {
        "table": "trm_harga_pokok_tran",
        "schema": "sch_erp_inventory",
        "date_col": "tgl_acc",
        "pks": ["kode_tran", "no_tran", "no_ref", "kode_cabang", "kode_barang"],
        "where": "EXTRACT(YEAR FROM tgl_acc) >= 2023"
    }
]

for tdef in tables:
    tbl = tdef["table"]
    schema = tdef["schema"]
    pks = tdef["pks"]
    date_col = tdef["date_col"]
    where = tdef["where"]
    
    cur.execute(f"SELECT count(1) FROM {schema}.{tbl} WHERE {where};")
    pg_cnt = cur.fetchone()[0]
    
    ch_cnt = int(query_ch(f"SELECT count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='P201';"))
    
    print(f"\n--- Table: {tbl} (PG: {pg_cnt}, CH: {ch_cnt}, Diff: {ch_cnt - pg_cnt:+d}) ---")
    
    # Check 2026-09
    cur.execute(f"SELECT count(1) FROM {schema}.{tbl} WHERE EXTRACT(YEAR FROM {date_col}) = 2026 AND EXTRACT(MONTH FROM {date_col}) = 9;")
    pg_sep = cur.fetchone()[0]
    ch_sep = int(query_ch(f"SELECT count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='P201' AND toYear({date_col})=2026 AND toMonth({date_col})=9;"))
    print(f"  Month 2026-09: PG={pg_sep}, CH={ch_sep}, Diff={ch_sep - pg_sep:+d}")
    
    pk_cols_pg = ", ".join([f"COALESCE({col}::text, '')" for col in pks])
    cur.execute(f"SELECT concat_ws('||', {pk_cols_pg}) FROM {schema}.{tbl} WHERE EXTRACT(YEAR FROM {date_col}) = 2026 AND EXTRACT(MONTH FROM {date_col}) = 9;")
    pg_keys = set(r[0] for r in cur.fetchall())

    pk_cols_ch = ", ".join([f"toString({col})" for col in pks])
    sql_ch = f"SELECT concat_ws('||', {pk_cols_ch}) FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='P201' AND toYear({date_col}) = 2026 AND toMonth({date_col}) = 9 FORMAT TabSeparated;"
    ch_raw = query_ch(sql_ch).strip()
    ch_keys = set(k for k in ch_raw.splitlines() if k)

    extra = ch_keys - pg_keys
    missing = pg_keys - ch_keys
    print(f"  Extra keys in CH: {len(extra)}")
    print(f"  Missing keys in CH: {len(missing)}")
    if extra:
        print(f"  Sample Extra: {list(extra)[:5]}")
    if missing:
        print(f"  Sample Missing: {list(missing)[:5]}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)
