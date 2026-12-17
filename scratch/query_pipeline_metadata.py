import psycopg2

try:
    conn = psycopg2.connect(host='war.darkosuite.com', port=8832, dbname='data_setting_sync', user='postgres', password='local_password', connect_timeout=5)
    cur = conn.cursor()
    cur.execute("SELECT target_table, original_query FROM pipeline_metadata WHERE target_table LIKE '%cabang%'")
    for r in cur.fetchall():
        print("TABLE:", r[0])
        print("QUERY:", r[1])
except Exception as e:
    print("Direct connect error, trying with standard password...", e)
    try:
        conn = psycopg2.connect(host='war.darkosuite.com', port=8832, dbname='data_setting_sync', user='postgres', password='postgre!PowerData@202608', connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT target_table, original_query FROM pipeline_metadata WHERE target_table LIKE '%cabang%'")
        for r in cur.fetchall():
            print("TABLE:", r[0])
            print("QUERY:", r[1])
    except Exception as e2:
        print("Error 2:", e2)
