import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2, subprocess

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

conn = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname="mbidarkopos", user=PG_USER, password=PG_PASS)
cur = conn.cursor()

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
    pg_total = cur.fetchone()[0]
    ch_total = int(query_ch(f"SELECT count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='P201';"))
    
    print(f"\n==========================================")
    print(f"Table {tbl}: PG={pg_total}, CH={ch_total}, Diff={ch_total - pg_total:+d}")
    print(f"==========================================")

    cur.execute(f"SELECT EXTRACT(YEAR FROM {date_col})::int, EXTRACT(MONTH FROM {date_col})::int, count(1) FROM {schema}.{tbl} WHERE {where} GROUP BY 1, 2;")
    pg_months = {(r[0], r[1]): r[2] for r in cur.fetchall()}

    ch_months_raw = query_ch(f"SELECT toYear({date_col}), toMonth({date_col}), count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='P201' GROUP BY 1, 2 FORMAT TabSeparated;").strip()
    ch_months = {}
    for line in ch_months_raw.splitlines():
        if line.strip():
            p = line.split('\t')
            ch_months[(int(p[0]), int(p[1]))] = int(p[2])

    diff_months = []
    all_m_keys = set(pg_months.keys()) | set(ch_months.keys())
    for ym in sorted(all_m_keys):
        p_c = pg_months.get(ym, 0)
        c_c = ch_months.get(ym, 0)
        if p_c != c_c:
            diff_months.append((ym[0], ym[1], p_c, c_c))

    for yr, mo, p_c, c_c in diff_months:
        print(f"  Diff Month {yr}-{mo:02d}: PG={p_c}, CH={c_c} (Diff={c_c - p_c:+d})")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
