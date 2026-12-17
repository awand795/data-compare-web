import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2

conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()

cur_meta.execute("""
    SELECT id, name, source_connection_id, target_connection_id, query_source, query_target 
    FROM sch_sync.templates 
    WHERE lower(name) LIKE '%pegawai%';
""")
rows = cur_meta.fetchall()
print(f"Total templates for pegawai: {len(rows)}")
for r in rows:
    print("="*60)
    print(f"Template ID: {r[0]} | Name: {r[1]}")
    print(f"Source Conn: {r[2]} | Target Conn: {r[3]}")
    print(f"Query Source:\n{r[4]}")
    print(f"Query Target:\n{r[5]}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
