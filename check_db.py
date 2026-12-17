import psycopg2

configs = [
    {"name": "SSI", "port": 41648, "db": "ssidarkoerp", "user": "dbadmin", "password": "SsiJakarta"},
    {"name": "BPI", "port": 41019, "db": "bpidarkoerp", "user": "dbadmin", "password": "SsiJakarta"}
]

for c in configs:
    try:
        conn = psycopg2.connect(host="127.0.0.1", port=c['port'], database=c['db'], user=c['user'], password=c['password'])
        cur = conn.cursor()
        cur.execute("SELECT current_database(), inet_server_addr(), inet_server_port()")
        print(f"{c['name']} connected to: {cur.fetchone()}")
    except Exception as e:
        print(f"{c['name']} error: {e}")
