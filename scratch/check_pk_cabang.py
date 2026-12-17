import subprocess

remote_code = r'''import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur = conn.cursor()
cur.execute("""
SELECT a.attname, format_type(a.atttypid, a.atttypmod) AS data_type
FROM pg_index i
JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
WHERE i.indrelid = 'sch_erp_hr.mhs_cabang'::regclass AND i.indisprimary;
""")
print("Primary Key of mhs_cabang:", cur.fetchall())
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
