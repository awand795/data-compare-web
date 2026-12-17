import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2

conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()

cur_meta.execute("""
    SELECT deploy_id, target_table, source_connection_id, source_connection_ids 
    FROM sch_sync.data_warehouse_pipelines 
    WHERE source_connection_id = '1785482651675' 
       OR source_connection_ids LIKE '%1785482651675%';
""")
rows = cur_meta.fetchall()
print(f"Total pipelines for BPI (1785482651675): {len(rows)}")
for r in rows:
    print(r)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
