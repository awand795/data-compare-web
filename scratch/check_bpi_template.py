import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2, json

conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()

cur_meta.execute("""
    SELECT id, name, table_mappings, custom_query_source, custom_query_target 
    FROM sch_sync.templates 
    WHERE id = 'tpl_1786413005119';
""")
r = cur_meta.fetchone()
print(f"Template Name: {r[1]}")
print("Table Mappings:")
if r[2]:
    try:
        mappings = json.loads(r[2])
        for m in mappings:
            src = m.get('source_table') or m.get('sourceTable') or m.get('source')
            tgt = m.get('target_table') or m.get('targetTable') or m.get('target')
            if 'pegawai' in str(src).lower() or 'pegawai' in str(tgt).lower():
                print(f"  Mapping: {m}")
    except Exception as e:
        print(r[2])

print("\nCustom Query Source:")
print(r[3])
print("\nCustom Query Target:")
print(r[4])
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
