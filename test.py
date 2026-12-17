import psycopg2

try:
    conn = psycopg2.connect(host='103.161.214.237', port=6432, dbname='dba_erp_demo', user='postgres', password='YOUR_ERP_PASSWORD')
    # Wait, the user has the password in conn.json or similar.
except Exception as e:
    print(e)
