import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess, psycopg2

CH_PASS = "click!EnergyData@202608"
PG_PORT = 35190
PG_USER = "dbadmin"
PG_PASS = "PosMedan"
PG_HOST = "127.0.0.1"

def query_ch(sql):
    p = subprocess.run(["clickhouse-client", "--password", CH_PASS, "--database", "dw_erp", "--multiquery"], input=sql, capture_output=True, text=True)
    return p.stdout.strip()

conn = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname="mbidarkopos", user=PG_USER, password=PG_PASS)
cur = conn.cursor()

tbl = "trh_penjualan"
schema = "sch_erp_inventory"
pks = ["no_ord_jl", "no_proses_jl"]

cols_raw = query_ch(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TabSeparated;").strip()
cols_ch = set(c.strip() for c in cols_raw.splitlines() if c.strip())

cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_schema = '{schema}' AND table_name = '{tbl}';")
cols_pg = [r[0] for r in cur.fetchall()]

cols = [c for c in cols_pg if c in cols_ch]
print("All common cols:", cols)

# Test query
missing_sample = ['SO12G0226002953||FJ12G022600002850']
where_conds = []
for k in missing_sample:
    parts = [p.replace("'", "''") for p in k.split('||')]
    c_pairs = []
    for j in range(len(pks)):
        if parts[j] == '':
            c_pairs.append(f"({pks[j]} = '' OR {pks[j]} IS NULL)")
        else:
            c_pairs.append(f"{pks[j]} = '{parts[j]}'")
    where_conds.append("(" + " AND ".join(c_pairs) + ")")

fetch_sql = f"SELECT {', '.join(cols)} FROM {schema}.{tbl} WHERE {' OR '.join(where_conds)};"
print("\nGenerated SQL:")
print(fetch_sql)

try:
    cur.execute(fetch_sql)
    rows = cur.fetchall()
    print("Fetched rows successfully:", len(rows))
except Exception as e:
    print("Fetch SQL failed:", e)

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
