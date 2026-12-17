import psycopg2

try:
    conn = psycopg2.connect(
        host="war.darkosuite.com",
        port=8832,
        dbname="data_setting_sync",
        user="postgres",
        password="dataAnalyticW2024"
    )
    cur = conn.cursor()
    cur.execute("SELECT id, name, host, port, use_ssh, ssh_host FROM sch_sync.connections WHERE name LIKE '%SSI%' OR name LIKE '%MKN%' OR name LIKE '%BPI%' OR name LIKE '%p0%' OR name LIKE '%P0%';")
    rows = cur.fetchall()
    for row in rows:
        print(row)
except Exception as e:
    print(e)
