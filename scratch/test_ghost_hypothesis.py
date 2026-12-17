import psycopg2
import requests
import json
import base64

def run_ch(query):
    r = requests.post(
        "http://127.0.0.1:8123/",
        params={"user": "default", "password": "click!EnergyData@202608", "database": "dw_erp"},
        data=(query.strip().rstrip(';') + " FORMAT TSV").encode('utf-8')
    )
    return r.text.strip()

meta_conn = psycopg2.connect(host="127.0.0.1", port=8832, user="postgres", password="postgre!PowerData@202608", dbname="data_setting_sync")
meta_cur = meta_conn.cursor()
meta_cur.execute("SELECT username, password, database_name FROM sch_sync.connections WHERE id = '1782782427132'")
u, p, d = meta_cur.fetchone()
try:
    p = base64.b64decode(p).decode('utf-8')
except: pass
meta_cur.execute("SELECT mappings FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b'")
m = json.loads(meta_cur.fetchone()[0])
meta_cur.close()
meta_conn.close()

pg = psycopg2.connect(host="127.0.0.1", port=41648, user=u, password=p, dbname=d)
q_src_all = m[0]['customQuerySource']
src_q = ""
for part in q_src_all.split('UNION ALL'):
    if 'TR-PENJUALAN-HEADER' in part:
        src_q = part.strip()
        break
print("Exact source query:\n", src_q)

# Strip SELECT 'TR-PENJUALAN-HEADER' AS kode_data, count(1) AS total FROM ...
# Replace count(1) with no_ord_jl, no_proses_jl
from_idx = src_q.upper().find("FROM")
pg_keys_sql = "SELECT no_ord_jl, no_proses_jl " + src_q[from_idx:]
print("Keys SQL:\n", pg_keys_sql)

cur = pg.cursor()
cur.execute(pg_keys_sql)
pg_keys = set(cur.fetchall())
cur.close()
pg.close()

ch_raw = run_ch("SELECT no_ord_jl, no_proses_jl, toString(version), is_deleted FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = 'P001'")
ch_keys = {}
for line in ch_raw.split('\n'):
    parts = line.split('\t')
    if len(parts) >= 4:
        ch_keys[(parts[0], parts[1])] = (parts[2], int(parts[3]))

diff_keys = set(ch_keys.keys()) - pg_keys
print(f"Postgres count: {len(pg_keys)}, ClickHouse view count: {len(ch_keys)}, Extra in CH view: {len(diff_keys)}")
for k in diff_keys:
    print("  Extra key in CH view:", k, "-> ver:", ch_keys[k][0], "is_del:", ch_keys[k][1])

# Also check raw parts in ClickHouse for one of these extra keys (without FINAL)
if diff_keys:
    sample_ord = list(diff_keys)[0][0]
    print(f"\nAll rows in ClickHouse raw table for sample order '{sample_ord}':")
    raw_rows = run_ch(f"SELECT no_ord_jl, no_proses_jl, toString(version), is_deleted, sync_dt FROM dw_erp.trh_penjualan WHERE kode_perusahaan = 'P001' AND no_ord_jl = '{sample_ord}'")
    print(raw_rows)
