import psycopg2
conn = psycopg2.connect('postgresql://dbadmin:MknJakarta@127.0.0.1:38689/mkndarkoerp')
cur = conn.cursor()
cur.execute("SELECT no_fak_jl FROM sch_erp_gudang.trd_spb WHERE no_tran = 'SPB10126001257'")
print(cur.fetchall())
