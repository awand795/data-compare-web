import psycopg2

DB_HOST = "122.248.253.73"
DB_PORT = 8832
DB_NAME = "dba_erp_demo"
DB_USER = "postgres"
DB_PASSWORD = "techRiderDevelop"

try:
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD)
    conn.autocommit = True
    cur = conn.cursor()
    
    print("Checking active transactions...")
    cur.execute("""
        SELECT pid, state, query, age(clock_timestamp(), query_start) 
        FROM pg_stat_activity 
        WHERE pid <> pg_backend_pid() 
        AND state IN ('active', 'idle in transaction');
    """)
    rows = cur.fetchall()
    
    if not rows:
        print("No blocking transactions found.")
    else:
        for row in rows:
            print(f"PID: {row[0]}, State: {row[1]}, Age: {row[3]}, Query: {row[2][:100]}")
            # Avoid killing autovacuum or replication
            if 'walsender' not in row[2] and 'autovacuum' not in row[2] and 'START_REPLICATION' not in row[2]:
                cur.execute(f"SELECT pg_terminate_backend({row[0]})")
                print(f"Terminated PID {row[0]}")
            else:
                print(f"Skipped system/replication process PID {row[0]}")
            
except Exception as e:
    print(f"Error: {e}")
