import psycopg2

conn_ssi = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur_ssi = conn_ssi.cursor()

# Check primary key in PostgreSQL for trh_penjualan and trd_penjualan
cur_ssi.execute("""
    SELECT tc.table_name, c.column_name
    FROM information_schema.table_constraints tc
    JOIN information_schema.constraint_column_usage c ON tc.constraint_name = c.constraint_name
    WHERE tc.constraint_type = 'PRIMARY KEY' 
      AND tc.table_name IN ('trh_penjualan', 'trd_penjualan', 'trd_spb')
      AND tc.table_schema IN ('sch_erp_inventory', 'sch_erp_gudang')
""")
print("=== PRIMARY KEYS IN POSTGRESQL ===")
for r in cur_ssi.fetchall():
    print(r)

# Check REPLICA IDENTITY in PostgreSQL
cur_ssi.execute("""
    SELECT c.relname, c.relreplident
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relname IN ('trh_penjualan', 'trd_penjualan', 'trd_spb')
      AND n.nspname IN ('sch_erp_inventory', 'sch_erp_gudang')
""")
print("\n=== REPLICA IDENTITY (d=default, f=full, n=nothing, i=index) ===")
for r in cur_ssi.fetchall():
    print(r)

conn_ssi.close()
