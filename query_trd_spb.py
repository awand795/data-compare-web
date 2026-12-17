import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT query FROM sch_sync.data_warehouse_pipelines WHERE target_table = 'trd_spb' AND source_connection_id = '1783347507839'")
print(cur.fetchone()[0])
