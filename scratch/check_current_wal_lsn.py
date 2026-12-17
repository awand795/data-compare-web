import psycopg2
import base64

meta_conn = psycopg2.connect(host="127.0.0.1", port=8832, user="postgres", password="postgre!PowerData@202608", dbname="data_setting_sync")
meta_cur = meta_conn.cursor()
meta_cur.execute("SELECT id, name, database_name, username, password FROM sch_sync.connections")
conns = {str(r[0]): r for r in meta_cur.fetchall()}
meta_cur.close()
meta_conn.close()

branches = {
    'SSI (P001)': ('1782782427132', 41648),
    'MKN (P003)': ('1783347507839', 38689),
    'BPI (P011)': ('1785482651675', 41019),
    'MBI (P201)': ('1781690258984', 35190),
    'MPI (P203)': ('1788509687700', 38270),
}

for name, (cid, port) in branches.items():
    c = conns[cid]
    p = c[4]
    try: p = base64.b64decode(p).decode('utf-8')
    except: pass
    try:
        conn = psycopg2.connect(host="127.0.0.1", port=port, user=c[3], password=p, dbname=c[2])
        cur = conn.cursor()
        cur.execute("SELECT pg_current_wal_lsn(), pg_wal_lsn_diff(pg_current_wal_lsn(), '0/0')")
        lsn_str, lsn_int = cur.fetchone()
        cur.close()
        conn.close()
        print(f"{name:<12} | Current LSN: {lsn_str:<12} | Decimal LSN: {lsn_int}")
    except Exception as e:
        print(f"{name:<12} | Error: {e}")
