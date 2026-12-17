import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT source_table, source_connection_id, target_table, topic, unique_keys FROM sch_sync.data_warehouse_pipelines WHERE target_table ILIKE '%PENJUALAN%'")
for r in cur.fetchall():
    print(r)
