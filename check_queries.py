import psycopg2

conn = psycopg2.connect(
    host="war.darkosuite.com",
    port=8832,
    database="data_setting_sync",
    user="postgres",
    password="dataAnalyticW2024"
)
cur = conn.cursor()
cur.execute("SELECT target_table, query FROM sch_sync.data_warehouse_pipelines")
rows = cur.fetchall()
for r in rows:
    if 'trd_penjualan' == r[0] or 'trd_spb' == r[0]:
        print(f"--- {r[0]} ---")
        print(r[1])
