import psycopg2, base64

mconn = psycopg2.connect(host='127.0.0.1', port=8832, user='postgres', password='postgre!PowerData@202608', dbname='data_setting_sync')
mcur = mconn.cursor()
mcur.execute("SELECT username, password, database_name FROM sch_sync.connections WHERE id = '1783347507839'")
u, p, d = mcur.fetchone()
try: p = base64.b64decode(p).decode('utf-8')
except: pass
mconn.close()

conn = psycopg2.connect(host='127.0.0.1', port=38689, user=u, password=p, dbname=d)
cur = conn.cursor()
cur.execute("""
    SELECT a.attname
    FROM   pg_index i
    JOIN   pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
    WHERE  i.indrelid = 'sch_erp_ar.trd_pelunasan_piutang'::regclass
    AND    i.indisprimary
""")
pks = [r[0] for r in cur.fetchall()]
print("PK of sch_erp_ar.trd_pelunasan_piutang:", pks)

cur.execute("""
    SELECT count(*), count(distinct (no_tran, kode_langganan, jenis_bayar, no_bukti))
    FROM sch_erp_ar.trd_pelunasan_piutang
    WHERE EXTRACT(YEAR FROM input_dt) >= 2023
""")
tot, dist = cur.fetchone()
print(f"Total: {tot}, Distinct: {dist}")
conn.close()
