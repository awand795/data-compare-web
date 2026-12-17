import psycopg2

conn_ssi = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur_ssi = conn_ssi.cursor()

# Check if SO00526004396 exists in trh_penjualan
cur_ssi.execute("SELECT * FROM sch_erp_inventory.trh_penjualan WHERE no_ord_jl = 'SO00526004396'")
print("trh_penjualan row:", cur_ssi.fetchone())

# Check in trd_penjualan
cur_ssi.execute("SELECT * FROM sch_erp_inventory.trd_penjualan WHERE no_ord_jl = 'SO00526004396'")
print("trd_penjualan rows:", cur_ssi.fetchall())

# Check in other tables (e.g. log_audit, batal, or history)
cur_ssi.execute("""
    SELECT table_schema, table_name 
    FROM information_schema.tables 
    WHERE table_name LIKE '%penjualan%' OR table_name LIKE '%batal%'
""")
print("\nTables related to penjualan/batal:")
for r in cur_ssi.fetchall():
    print(r)

conn_ssi.close()
