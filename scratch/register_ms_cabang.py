import subprocess, json, urllib.request, time

remote_code = r'''import psycopg2, json, urllib.request, time, subprocess

# 1. Add table to PostgreSQL publication
print("1. Adding sch_erp_hr.mhs_cabang to PostgreSQL publication...")
conn = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
conn.autocommit = True
cur = conn.cursor()

try:
    cur.execute("ALTER PUBLICATION pub_slot_p001_ssi_erp_shared ADD TABLE sch_erp_hr.mhs_cabang;")
    print("-> Successfully added to publication!")
except Exception as e:
    print("-> Publication note:", e)

cur.execute("SELECT tablename FROM pg_publication_tables WHERE pubname = 'pub_slot_p001_ssi_erp_shared' AND tablename = 'mhs_cabang';")
print("Verified publication table:", cur.fetchall())

# 2. Update Debezium connector source-p001_ssi_erp-shared
print("\n2. Updating Debezium connector table.include.list...")
req = urllib.request.urlopen("http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
cfg = json.load(req)

current_tables = set(t.strip() for t in cfg.get("table.include.list", "").split(",") if t.strip())
print(f"Current tables count: {len(current_tables)}")
current_tables.add("sch_erp_hr.mhs_cabang")
new_tables_str = ",".join(sorted(current_tables))
cfg["table.include.list"] = new_tables_str
print(f"New tables count: {len(current_tables)}")

put_req = urllib.request.Request(
    "http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config",
    data=json.dumps(cfg).encode('utf-8'),
    headers={"Content-Type": "application/json"},
    method="PUT"
)
resp = urllib.request.urlopen(put_req)
print("PUT status:", resp.status)

time.sleep(4)

# Check connector status
req_status = urllib.request.urlopen("http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/status")
status_data = json.load(req_status)
print("Connector state:", status_data.get("connector", {}).get("state"))
for t in status_data.get("tasks", []):
    print(f"Task {t.get('id')} state: {t.get('state')}")

# 3. Trigger update on sch_erp_hr.mhs_cabang so all rows (especially C007) are emitted
print("\n3. Triggering update on PostgreSQL sch_erp_hr.mhs_cabang...")
cur.execute("UPDATE sch_erp_hr.mhs_cabang SET nama_cabang = nama_cabang;")
print(f"Updated {cur.rowcount} rows in sch_erp_hr.mhs_cabang!")

cur.close()
conn.close()

# 4. Wait for ClickHouse sink ingestion
print("\n4. Waiting 6 seconds for CDC streaming to Kafka and ClickHouse ingestion...")
time.sleep(6)

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("\n=== CLICKHOUSE v_ms_cabang (P001) ROWS ===")
print(run_ch("SELECT kode_perusahaan, kode_cabang, nama_cabang, sync_dt FROM v_ms_cabang WHERE kode_perusahaan = 'P001' ORDER BY kode_cabang FORMAT TabSeparatedWithNames"))

print("\n=== FINAL COUNT IN CLICKHOUSE FOR P001 ===")
print("Total rows:", run_ch("SELECT count() FROM v_ms_cabang WHERE kode_perusahaan = 'P001'"))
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
