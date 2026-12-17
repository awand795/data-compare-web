import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess, json

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. SOURCE CONNECTIONS (BPI) ===")
print(run("""PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -x -c "
SELECT id, name, company_code, host, port, database_name, schema_name, kafka_connector_name 
FROM sch_sync.source_connections 
WHERE lower(name) LIKE '%bpi%' OR lower(company_code) LIKE '%bpi%' OR lower(database_name) LIKE '%bpi%';
" """))

print("\n=== 2. PIPELINES FOR MS_PEGAWAI_HR ===")
print(run("""PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -x -c "
SELECT deploy_id, pipeline_name, target_table, source_table, source_connection_id, source_connection_ids, query_transformation, status
FROM sch_sync.data_warehouse_pipelines 
WHERE lower(target_table) LIKE '%pegawai%';
" """))

print("\n=== 3. ALL KAFKA CONNECTORS WITH BPI / PEGAWAI ===")
connectors = json.loads(run("curl -s http://127.0.0.1:8083/connectors"))
bpi_or_pegawai_conn = [c for c in connectors if 'bpi' in c.lower() or 'pegawai' in c.lower()]
print(bpi_or_pegawai_conn)

print("\n=== 4. DETAIL OF SINK CONNECTORS FOR PEGAWAI ===")
for c in bpi_or_pegawai_conn:
    if 'sink' in c.lower():
        cfg = json.loads(run(f"curl -s http://127.0.0.1:8083/connectors/{c}/config"))
        print(f"--- {c} ---")
        print("  topics:", cfg.get('topics'))
        print("  table:", cfg.get('clickhouse.table.name'))

print("\n=== 5. DETAIL OF SOURCE CONNECTOR FOR BPI ===")
for c in bpi_or_pegawai_conn:
    if 'source' in c.lower() or 'bpi' in c.lower() and 'sink' not in c.lower():
        cfg = json.loads(run(f"curl -s http://127.0.0.1:8083/connectors/{c}/config"))
        print(f"--- {c} ---")
        print("  database.hostname:", cfg.get('database.hostname'))
        print("  database.dbname:", cfg.get('database.dbname'))
        print("  database.server.name:", cfg.get('database.server.name'))
        print("  table.include.list:", cfg.get('table.include.list'))
        print("  schema.include.list:", cfg.get('schema.include.list'))

print("\n=== 6. KAFKA TOPICS FOR BPI ===")
print(run("/opt/kafka_2.13-3.7.1/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list | grep -iE 'bpi|p002' | grep -i 'pegawai'"))

print("\n=== 7. CLICKHOUSE dw_erp.ms_pegawai_hr ROWS BY KODE_PERUSAHAAN ===")
print(run("""clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query "
SELECT kode_perusahaan, count(), countIf(is_deleted=0) FROM dw_erp.ms_pegawai_hr GROUP BY kode_perusahaan;
" """))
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
