import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2, json, subprocess

conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()

print("=== 1. PIPELINES FOR MS_PEGAWAI_HR ===")
cur_meta.execute("""
    SELECT deploy_id, pipeline_name, target_table, source_table, source_connection_id, source_connection_ids, status, query_transformation 
    FROM sch_sync.data_warehouse_pipelines 
    WHERE lower(target_table) LIKE '%pegawai%';
""")
for r in cur_meta.fetchall():
    print(f"Deploy ID: {r[0]}")
    print(f"  Name: {r[1]}")
    print(f"  Target: {r[2]}")
    print(f"  Source Table: {r[3]}")
    print(f"  Source Conn ID: {r[4]}")
    print(f"  Source Conn IDs: {r[5]}")
    print(f"  Status: {r[6]}")
    print(f"  Query:\n{r[7]}\n")

print("=== 2. SOURCE CONNECTIONS (BPI) ===")
cur_meta.execute("""
    SELECT id, name, company_code, host, port, database_name, schema_name, kafka_connector_name 
    FROM sch_sync.source_connections 
    WHERE lower(name) LIKE '%bpi%' OR lower(company_code) LIKE '%bpi%' OR lower(database_name) LIKE '%bpi%' OR company_code='P011';
""")
for r in cur_meta.fetchall():
    print(f"ID: {r[0]} | Name: {r[1]} | Code: {r[2]} | Host: {r[3]}:{r[4]} | DB: {r[5]} | Schema: {r[6]} | Connector: {r[7]}")

print("\n=== 3. SINK CONNECTORS CURRENT CONFIG ===")
res = subprocess.check_output("curl -s http://127.0.0.1:8083/connectors", shell=True, text=True)
all_conns = json.loads(res)
for c in all_conns:
    if 'pegawai' in c.lower() and 'sink' in c.lower():
        cfg = json.loads(subprocess.check_output(f"curl -s http://127.0.0.1:8083/connectors/{c}/config", shell=True, text=True))
        print(f"\nSink: {c}")
        print(f"  topics: {cfg.get('topics')}")
        print(f"  clickhouse.table.name: {cfg.get('clickhouse.table.name')}")

print("\n=== 4. CLICKHOUSE TABLES & MVS FOR PEGAWAI ===")
ch_out = subprocess.check_output("clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"SHOW TABLES LIKE '%pegawai%';\"", shell=True, text=True)
print(ch_out.strip())

print("\n=== 5. CLICKHOUSE ROWS IN ms_pegawai_hr FOR BPI (P011) ===")
ch_rows = subprocess.check_output("clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"SELECT * FROM dw_erp.ms_pegawai_hr WHERE kode_perusahaan='P011' FORMAT Vertical;\"", shell=True, text=True)
print(ch_rows.strip())
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
with open("scratch/bpi_pegawai_out.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print(res.stdout[:3500])
