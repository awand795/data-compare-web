import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT target_table, query FROM sch_sync.data_warehouse_pipelines WHERE target_table IN ('trm_penjualan_merek', 'trm_penjualan_faktur')")
for r in cur.fetchall(): print('---', r[0], '---\n', r[1])
