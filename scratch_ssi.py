import psycopg2
conn = psycopg2.connect('postgresql://dbadmin:SsiJakarta@ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com:5432/ssidarkoerp')
cur = conn.cursor()
cur.execute("SELECT a.attname FROM pg_index i JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) WHERE i.indrelid = 'sch_erp_inventory.trd_penjualan'::regclass AND i.indisprimary;")
print(cur.fetchall())
