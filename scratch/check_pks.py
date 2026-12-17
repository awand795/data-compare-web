import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2, subprocess

PG_PORT = 35190
PG_USER = "dbadmin"
PG_PASS = "PosMedan"
PG_HOST = "127.0.0.1"

conn = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname="mbidarkopos", user=PG_USER, password=PG_PASS)
cur = conn.cursor()

for tbl, schema in [
    ("trd_pemindahan_barang", "sch_erp_gudang"),
    ("trh_pemindahan_barang", "sch_erp_gudang"),
    ("trd_penjualan", "sch_erp_inventory"),
    ("trh_penjualan", "sch_erp_inventory"),
    ("trm_harga_pokok_tran", "sch_erp_inventory")
]:
    cur.execute(f"""
        SELECT kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
        WHERE tc.constraint_type = 'PRIMARY KEY'
          AND tc.table_schema = '{schema}'
          AND tc.table_name = '{tbl}'
        ORDER BY kcu.ordinal_position;
    """)
    pks_pg = [r[0] for r in cur.fetchall()]
    
    # ClickHouse primary key
    ch_pk = subprocess.check_output(f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"SELECT primary_key, sorting_key FROM system.tables WHERE database='dw_erp' AND name='{tbl}';\"", shell=True, text=True).strip()
    print(f"Table {tbl}:")
    print(f"  PG PK: {pks_pg}")
    print(f"  CH Keys: {ch_pk}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
