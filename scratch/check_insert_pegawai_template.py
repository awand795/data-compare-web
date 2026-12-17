import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2

conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()

cur_meta.execute("""
    SELECT id, name, custom_query_source, custom_query_target 
    FROM sch_sync.templates 
    WHERE id = 'tpl_1785898698770';
""")
r = cur_meta.fetchone()
print(f"Template: {r[1]}")
print("--- SOURCE QUERY ---")
print(r[2])
print("--- TARGET QUERY ---")
print(r[3])
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
