import psycopg2
import json

conn = psycopg2.connect(
    host='127.0.0.1',
    port=8832,
    user='postgres',
    password='postgre!PowerData@202608',
    dbname='data_setting_sync'
)
cur = conn.cursor()
cur.execute("SELECT mappings FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b'")
mappings = json.loads(cur.fetchone()[0])
src_q = mappings[0]['customQuerySource']
tgt_q = mappings[0]['customQueryTarget']

print("=== SRC QUERIES FOR PENJUALAN & SPB ===")
for part in src_q.split('UNION ALL'):
    if any(k in part for k in ['TR-PENJUALAN-HEADER', 'TR-PENJUALAN-DETAIL', 'TR-SPB-DETAIL']):
        print(part.strip())
        print("---")

print("\n=== TGT QUERIES FOR PENJUALAN & SPB ===")
for part in tgt_q.split('UNION ALL'):
    if any(k in part for k in ['TR-PENJUALAN-HEADER', 'TR-PENJUALAN-DETAIL', 'TR-SPB-DETAIL']):
        print(part.strip())
        print("---")

# Also check source connector for P001: what port does it connect to?
import urllib.request
req = urllib.request.Request("http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
with urllib.request.urlopen(req) as resp:
    cfg = json.loads(resp.read().decode('utf-8'))
    print("\n=== P001 SOURCE CONNECTOR CONFIG ===")
    print("Hostname:", cfg.get('database.hostname'))
    print("Port:", cfg.get('database.port'))
    print("DB:", cfg.get('database.dbname'))
