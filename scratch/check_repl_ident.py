import subprocess

remote_code = r'''import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

for t in ['trh_penjualan', 'trd_penjualan', 'trm_harga_pokok_tran']:
    cur.execute(f"SELECT relreplident FROM pg_class WHERE relname = '{t}' AND relnamespace = 'sch_erp_inventory'::regnamespace")
    row = cur.fetchone()
    repl = row[0] if row else 'none'
    print(f"Table {t} REPLICA IDENTITY: {repl} (d=default, f=full, n=nothing, i=index)")

    cur.execute(f"""
    SELECT a.attname
    FROM pg_index i
    JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
    WHERE i.indrelid = ('sch_erp_inventory.' || '{t}')::regclass AND i.indisprimary;
    """)
    print(f"  PK in PG: {[r[0] for r in cur.fetchall()]}")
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
