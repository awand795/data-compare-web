import psycopg2
import requests
import json
import base64

def decode_pwd(p):
    if not p: return ""
    try: return base64.b64decode(p).decode('utf-8')
    except Exception: return p

# 1. Connect to meta database
meta_conn = psycopg2.connect(
    host="127.0.0.1", port=8832, 
    user="postgres", password="postgre!PowerData@202608", 
    dbname="data_setting_sync"
)
meta_cur = meta_conn.cursor()
meta_cur.execute("SELECT id, name, database_name, username, password FROM sch_sync.connections")
conns_info = {
    str(cid): {"name": name, "dbname": dbname, "username": uname, "password": decode_pwd(pwd)}
    for cid, name, dbname, uname, pwd in meta_cur.fetchall()
}
meta_cur.close()
meta_conn.close()

tunnel_ports = {
    'SSI': ('1782782427132', 41648, 'P001'),
    'MKN': ('1783347507839', 38689, 'P003'),
    'MBI': ('1781690258984', 35190, 'P201'),
}

def run_ch(query):
    r = requests.post(
        "http://127.0.0.1:8123/",
        params={"user": "default", "password": "click!EnergyData@202608", "database": "dw_erp"},
        data=(query.strip().rstrip(';') + " FORMAT TSV").encode('utf-8')
    )
    if r.status_code != 200:
        return f"CH ERROR: {r.text}"
    return r.text.strip()

# Check SSI TR-PENJUALAN-HEADER
print("=== SSI TR-PENJUALAN-HEADER GHOST ROWS ===")
cid, port, bcode = tunnel_ports['SSI']
cinfo = conns_info[cid]
pg_ssi = psycopg2.connect(host="127.0.0.1", port=port, user=cinfo['username'], password=cinfo['password'], dbname=cinfo['dbname'])
cur = pg_ssi.cursor()
cur.execute("SELECT table_schema FROM information_schema.tables WHERE table_name = 'trh_penjualan' LIMIT 1")
sch = cur.fetchone()[0]
print("trh_penjualan schema:", sch)
cur.execute(f"SELECT no_faktur FROM {sch}.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_tran) >= 2023")
pg_ssi_fakturs = set(r[0] for r in cur.fetchall())
cur.close()

ch_ssi_fakturs_raw = run_ch("SELECT no_faktur, version, is_deleted, toString(tgl_tran) FROM v_trh_penjualan WHERE kode_perusahaan = 'P001'")
ch_ssi_fakturs = {}
for line in ch_ssi_fakturs_raw.split('\n'):
    parts = line.split('\t')
    if len(parts) >= 4:
        ch_ssi_fakturs[parts[0]] = (parts[1], parts[2], parts[3])

extra_fakturs = set(ch_ssi_fakturs.keys()) - pg_ssi_fakturs
print(f"Postgres SSI count: {len(pg_ssi_fakturs)}, CH SSI count: {len(ch_ssi_fakturs)}, Extra in CH: {len(extra_fakturs)}")
for ef in extra_fakturs:
    v, d, dt = ch_ssi_fakturs[ef]
    print(f"  Extra Faktur: {ef} | Version: {v} | is_deleted: {d} | tgl_tran: {dt}")

# Check SSI TR-SPB-DETAIL
print("\n=== SSI TR-SPB-DETAIL GHOST ROWS ===")
cur = pg_ssi.cursor()
cur.execute("SELECT table_schema FROM information_schema.tables WHERE table_name = 'trd_spb' LIMIT 1")
sch_spb = cur.fetchone()[0]
print("trd_spb schema:", sch_spb)
cur.execute(f"SELECT no_spb, no_urut_spb FROM {sch_spb}.trd_spb WHERE EXTRACT(YEAR FROM input_dt) >= 2023")
pg_spb_keys = set((r[0], r[1]) for r in cur.fetchall())
cur.close()

ch_spb_raw = run_ch("SELECT no_spb, no_urut_spb, version, is_deleted, toString(input_dt) FROM v_trd_spb WHERE kode_perusahaan = 'P001'")
ch_spb_keys = {}
for line in ch_spb_raw.split('\n'):
    parts = line.split('\t')
    if len(parts) >= 5:
        ch_spb_keys[(parts[0], int(parts[1]))] = (parts[2], parts[3], parts[4])

extra_spb = set(ch_spb_keys.keys()) - pg_spb_keys
print(f"Postgres SSI SPB count: {len(pg_spb_keys)}, CH SSI SPB count: {len(ch_spb_keys)}, Extra in CH: {len(extra_spb)}")
for ek in extra_spb:
    v, d, dt = ch_spb_keys[ek]
    print(f"  Extra SPB: {ek} | Version: {v} | is_deleted: {d} | input_dt: {dt}")

pg_ssi.close()
