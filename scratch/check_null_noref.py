import subprocess

remote_code = r'''import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

cur.execute("SELECT no_ref IS NULL, no_ref = '', no_ref FROM sch_erp_inventory.trm_harga_pokok_tran WHERE no_tran = 'MPG14G0126005440' AND kode_barang = '16700K46N02'")
print(cur.fetchall())
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
