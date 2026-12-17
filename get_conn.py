import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT * FROM sch_sync.connections WHERE id = '1782782427132'")
for r in cur.fetchall():
    print(r)
