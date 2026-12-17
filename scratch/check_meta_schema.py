import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2, json, subprocess, traceback

try:
    conn_meta = psycopg2.connect(
        host="127.0.0.1", port=8832, dbname="data_setting_sync",
        user="postgres", password="postgre!PowerData@202608"
    )
    cur_meta = conn_meta.cursor()
    print("Postgres Connected successfully!")
except Exception as e:
    print("Connection error:", e)
    traceback.print_exc()
    sys.exit(1)

print("\n=== COLUMNS OF data_warehouse_pipelines ===")
try:
    cur_meta.execute("""
        SELECT column_name FROM information_schema.columns 
        WHERE table_schema = 'sch_sync' AND table_name = 'data_warehouse_pipelines';
    """)
    cols = [r[0] for r in cur_meta.fetchall()]
    print(cols)
except Exception as e:
    print("Error getting cols:", e)
    traceback.print_exc()

print("\n=== PIPELINES FOR PEGAWAI ===")
try:
    cur_meta.execute("""
        SELECT * FROM sch_sync.data_warehouse_pipelines 
        WHERE lower(target_table) LIKE '%pegawai%';
    """)
    rows = cur_meta.fetchall()
    for r in rows:
        print(dict(zip(cols, r)))
except Exception as e:
    print("Error querying pipelines:", e)
    traceback.print_exc()

print("\n=== SOURCE CONNECTIONS ===")
try:
    cur_meta.execute("""
        SELECT id, name, company_code, host, port, database_name, schema_name, kafka_connector_name 
        FROM sch_sync.source_connections;
    """)
    for r in cur_meta.fetchall():
        print(r)
except Exception as e:
    print("Error querying connections:", e)
    traceback.print_exc()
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
