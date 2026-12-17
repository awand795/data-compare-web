import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute('''
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'api_endpoints' AND column_name = 'ip_allowlist'
''')
row = cur.fetchone()
print('Column ip_allowlist status:', row)

