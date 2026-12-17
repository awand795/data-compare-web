import psycopg2

conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT * FROM sch_sync.connections LIMIT 1")
cols = [desc[0] for desc in cur.description]
print("Cols:", cols)

cur.execute("SELECT id, name, type, host FROM sch_sync.connections")
for c in cur.fetchall():
    print(f"ID: {c[0]} | Name: {c[1]} | Type: {c[2]} | Host: {c[3]}")
