import subprocess

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3"
]

script = '''
import psycopg2

conn = psycopg2.connect(
    host="war.darkosuite.com",
    port=8832,
    dbname="data_setting_sync",
    user="postgres",
    password="postgre!PowerData@202608"
)
cur = conn.cursor()
cur.execute("""
    SELECT name, group_name, cron_expression, updated_at 
    FROM sch_sync.api_scheduler_configs 
    WHERE group_name IN ('GET-DATA-MASTER-CABANG-HR', 'GET-DATA-MASTER-PEGAWAI-HR')
    ORDER BY group_name, name
    LIMIT 10;
""")
rows = cur.fetchall()
for r in rows:
    print(f"[{r[1]}] {r[0]:<45} | Cron: {r[2]} | UpdatedAt: {r[3]}")
conn.close()
'''

p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
out, err = p.communicate(input=script)
print(out)
if err:
    print("Err:", err)
