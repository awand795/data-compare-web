import psycopg2
try:
    conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/metabase')
    cur = conn.cursor()
    cur.execute('''
        SELECT pid, state, now() - query_start as duration, query 
        FROM pg_stat_activity 
        WHERE state != 'idle' AND pid != pg_backend_pid()
        ORDER BY duration DESC;
    ''')
    rows = cur.fetchall()
    print('=== Active PostgreSQL Queries ===')
    if not rows:
        print('Tidak ada query active di PostgreSQL.')
    for r in rows:
        print(r)
except Exception as e:
    print('Error checking postgres:', e)

