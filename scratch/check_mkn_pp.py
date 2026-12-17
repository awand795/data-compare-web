import psycopg2, json

conn = psycopg2.connect(host='127.0.0.1', port=8832, user='postgres', password='postgre!PowerData@202608', dbname='data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT mappings FROM sch_sync.schedules WHERE id = '29d4a1ba-9591-4cd1-a1b7-30ce3ad56178'")
m = json.loads(cur.fetchone()[0])
for part in m[0]['customQuerySource'].split('UNION ALL'):
    if 'TR-PELUNASAN-PIUTANG' in part:
        print("MKN Query:", part.strip())
conn.close()
