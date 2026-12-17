import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT * FROM sch_sync.data_warehouse_pipelines WHERE target_table = 'trd_penjualan'")
rows = cur.fetchall()
print(len(rows))
for i, col in enumerate(cur.description):
    print(f'{i}: {col.name}')
