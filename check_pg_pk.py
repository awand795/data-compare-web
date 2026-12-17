import psycopg2
conn = psycopg2.connect('postgresql://dbadmin:MknJakarta@127.0.0.1:38689/mkndarkoerp')
cur = conn.cursor()
cur.execute("SELECT a.attname FROM pg_index i JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) WHERE i.indrelid = 'sch_erp_gudang.trd_spb'::regclass AND i.indisprimary;")
print(cur.fetchall())
