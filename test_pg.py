import psycopg2
conn = psycopg2.connect('postgresql://dbadmin:SsiJakarta@ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com:8832/ssidarkoerp')
cur = conn.cursor()
cur.execute("SELECT 1")
print('Success')
