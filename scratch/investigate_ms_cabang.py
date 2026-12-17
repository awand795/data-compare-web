import subprocess, json

remote_code = r'''import psycopg2, urllib.request, json

# 1. Check rows in PostgreSQL ssidarkoerp: sch_erp_hr.mhs_cabang
conn = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur = conn.cursor()
cur.execute("SELECT kode_cabang, nama_cabang, input_dt, update_dt FROM sch_erp_hr.mhs_cabang ORDER BY kode_cabang")
pg_rows = cur.fetchall()
print(f"=== POSTGRESQL sch_erp_hr.mhs_cabang ({len(pg_rows)} rows) ===")
for r in pg_rows:
    print(r)

# 2. Check publication in Postgres
cur.execute("""
SELECT pubname, tablename, schemaname 
FROM pg_publication_tables 
WHERE tablename LIKE '%cabang%'
""")
print("\n=== POSTGRES PUBLICATION TABLES ===")
for r in cur.fetchall():
    print(r)

# 3. Check Debezium connector config on http://127.0.0.1:8083
try:
    req = urllib.request.urlopen("http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
    cfg = json.load(req)
    print("\n=== DEBEZIUM CONNECTOR: source-p001_ssi_erp-shared ===")
    print("table.include.list:", cfg.get("table.include.list", "ALL"))
    print("publication.name:", cfg.get("publication.name"))
    print("schema.include.list:", cfg.get("schema.include.list"))
except Exception as e:
    print("Debezium err:", e)

# 4. Check Kafka topics via docker or kafka
import subprocess
try:
    k_topics = subprocess.check_output("docker exec kafka kafka-topics.sh --bootstrap-server localhost:9092 --list 2>/dev/null || docker exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list 2>/dev/null", shell=True, text=True)
    cabang_topics = [t for t in k_topics.splitlines() if 'cabang' in t]
    print("\n=== KAFKA TOPICS MATCHING 'cabang' ===")
    print(cabang_topics)
except Exception as e:
    print("Kafka err:", e)

# 5. Check ClickHouse target
try:
    ch_out = subprocess.check_output("clickhouse-client --query \"SELECT kode_perusahaan, kode_cabang, nama_cabang FROM v_ms_cabang WHERE kode_perusahaan = 'P001' FORMAT TabSeparatedWithNames\" 2>/dev/null || docker exec clickhouse-server clickhouse-client --query \"SELECT kode_perusahaan, kode_cabang, nama_cabang FROM v_ms_cabang WHERE kode_perusahaan = 'P001' FORMAT TabSeparatedWithNames\"", shell=True, text=True)
    print("\n=== CLICKHOUSE v_ms_cabang (P001) ===")
    print(ch_out.strip())
except Exception as e:
    print("Clickhouse err:", e)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True)
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
