import subprocess

remote_code = r'''import psycopg2

conn_pg = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur_pg = conn_pg.cursor()

cur_pg.execute("""
SELECT no_ord_jl, count(DISTINCT no_proses_jl) 
FROM sch_erp_inventory.trh_penjualan 
GROUP BY no_ord_jl 
HAVING count(DISTINCT no_proses_jl) > 1 
LIMIT 10
""")
print("Multiple no_proses_jl per no_ord_jl in trh_penjualan:", cur_pg.fetchall())

cur_pg.execute("""
SELECT count(1)
FROM sch_erp_inventory.trh_penjualan
WHERE no_proses_jl LIKE 'FS%'
""")
print("Count of active FS% in trh_penjualan:", cur_pg.fetchone()[0])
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
