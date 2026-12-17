import subprocess

remote_code = r'''import psycopg2

conn_pg = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur_pg = conn_pg.cursor()

ord = 'SO12G0226002943'
cur_pg.execute(f"SELECT no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl, tgl_ord_jl FROM sch_erp_inventory.trh_penjualan WHERE no_ord_jl = '{ord}'")
print(f"PG trh_penjualan for {ord}:", cur_pg.fetchall())

cur_pg.execute(f"SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual, tgl_ord_jl FROM sch_erp_inventory.trd_penjualan WHERE no_ord_jl = '{ord}'")
print(f"PG trd_penjualan for {ord}:", cur_pg.fetchall())
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
