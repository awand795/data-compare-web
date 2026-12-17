import psycopg2
import requests
import json
import base64

meta_conn = psycopg2.connect(host="127.0.0.1", port=8832, user="postgres", password="postgre!PowerData@202608", dbname="data_setting_sync")
meta_cur = meta_conn.cursor()
meta_cur.execute("SELECT id, name, database_name, username, password FROM sch_sync.connections")
conns_info = {str(r[0]): r for r in meta_cur.fetchall()}
meta_cur.close()
meta_conn.close()

def decode_p(p):
    try: return base64.b64decode(p).decode('utf-8')
    except: return p

def run_ch(q):
    r = requests.post("http://127.0.0.1:8123/", params={"user": "default", "password": "click!EnergyData@202608", "database": "dw_erp"}, data=(q.strip().rstrip(';') + " FORMAT TSV").encode('utf-8'))
    return r.text.strip()

# Check SSI Ghost Rows
c_ssi = conns_info['1782782427132']
pg_ssi = psycopg2.connect(host="127.0.0.1", port=41648, user=c_ssi[3], password=decode_p(c_ssi[4]), dbname=c_ssi[2])

# 1. SSI trh_penjualan
cur = pg_ssi.cursor()
cur.execute("SELECT no_ord_jl, no_proses_jl FROM sch_erp_inventory.trh_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_fak_jl) >= 2023")
pg_trh_ssi = set(cur.fetchall())
cur.close()

ch_trh_raw = run_ch("SELECT no_ord_jl, no_proses_jl FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = 'P001'")
ch_trh_ssi = set(tuple(line.split('\t')) for line in ch_trh_raw.split('\n') if len(line.split('\t')) >= 2)
extra_trh_ssi = ch_trh_ssi - pg_trh_ssi
print("SSI TRH Penjualan Extra:", len(extra_trh_ssi))
for e in extra_trh_ssi:
    print("  TRH Extra:", e)

# 2. SSI trd_spb
cur = pg_ssi.cursor()
cur.execute("SELECT no_tran, no_fak_jl, no_packing FROM sch_erp_gudang.trd_spb a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
pg_spb_ssi = set(cur.fetchall())
cur.close()

ch_spb_raw = run_ch("SELECT no_tran, no_fak_jl, no_packing FROM dw_erp.v_trd_spb WHERE kode_perusahaan = 'P001'")
ch_spb_ssi = set(tuple(line.split('\t')) for line in ch_spb_raw.split('\n') if len(line.split('\t')) >= 3)
extra_spb_ssi = ch_spb_ssi - pg_spb_ssi
print("\nSSI TRD SPB Extra:", len(extra_spb_ssi))
for e in extra_spb_ssi:
    print("  SPB Extra:", e)

# 3. MKN trh_penjualan
c_mkn = conns_info['1783347507839']
pg_mkn = psycopg2.connect(host="127.0.0.1", port=38689, user=c_mkn[3], password=decode_p(c_mkn[4]), dbname=c_mkn[2])
cur = pg_mkn.cursor()
cur.execute("SELECT no_ord_jl, no_proses_jl FROM sch_erp_inventory.trh_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_fak_jl) >= 2023")
pg_trh_mkn = set(cur.fetchall())
cur.close()

ch_trh_mkn_raw = run_ch("SELECT no_ord_jl, no_proses_jl FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = 'P003'")
ch_trh_mkn = set(tuple(line.split('\t')) for line in ch_trh_mkn_raw.split('\n') if len(line.split('\t')) >= 2)
extra_trh_mkn = ch_trh_mkn - pg_trh_mkn
print("\nMKN TRH Penjualan Extra:", len(extra_trh_mkn))
for e in extra_trh_mkn:
    print("  MKN TRH Extra:", e)

pg_ssi.close()
pg_mkn.close()
