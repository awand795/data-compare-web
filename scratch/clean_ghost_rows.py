import psycopg2
import requests
import json
import base64
import time

def decode_pwd(p):
    if not p: return ""
    try: return base64.b64decode(p).decode('utf-8')
    except Exception: return p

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
    query_clean = query.strip().rstrip(';')
    r = requests.post(
        "http://127.0.0.1:8123/",
        params={"user": "default", "password": "click!EnergyData@202608", "database": "dw_erp"},
        data=(query_clean + " FORMAT TSV").encode('utf-8')
    )
    if r.status_code != 200:
        return f"CH ERROR: {r.text}"
    return r.text.strip()

def run_ch_exec(query):
    query_clean = query.strip().rstrip(';')
    r = requests.post(
        "http://127.0.0.1:8123/",
        params={"user": "default", "password": "click!EnergyData@202608", "database": "dw_erp"},
        data=query_clean.encode('utf-8')
    )
    if r.status_code != 200:
        return f"CH ERROR: {r.text}"
    return "OK"

def wait_for_mutations():
    while True:
        res = run_ch("SELECT count(*) FROM system.mutations WHERE not is_done")
        if res.startswith("CH ERROR"):
            print("Error checking mutations:", res)
            break
        cnt = int(res) if res else 0
        if cnt == 0:
            print("All ClickHouse mutations completed.")
            break
        print(f"Waiting for {cnt} mutation(s) to finish...")
        time.sleep(2)

# =========================================================================
# 1. CLEAN SSI (P001)
# =========================================================================
print("=" * 60)
print("CLEANING GHOST ROWS IN SSI (P001)")
print("=" * 60)
cid, port, bcode = tunnel_ports['SSI']
cinfo = conns_info[cid]
pg_ssi = psycopg2.connect(host="127.0.0.1", port=port, user=cinfo['username'], password=cinfo['password'], dbname=cinfo['dbname'])

# A. trh_penjualan
cur = pg_ssi.cursor()
cur.execute("SELECT no_ord_jl, no_proses_jl FROM sch_erp_inventory.trh_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_fak_jl) >= 2023")
pg_keys = set(cur.fetchall())
cur.close()

ch_raw = run_ch(f"SELECT no_ord_jl, no_proses_jl FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = '{bcode}'")
ch_keys = set(tuple(line.split('\t')) for line in ch_raw.split('\n') if len(line.split('\t')) >= 2)
extra_trh = ch_keys - pg_keys
print(f"SSI trh_penjualan extra rows: {len(extra_trh)}")
if extra_trh:
    # Delete ghost rows
    del_tuples = ", ".join(f"('{ord_id}', '{proc_id}')" for ord_id, proc_id in extra_trh)
    del_sql = f"ALTER TABLE dw_erp.trh_penjualan DELETE WHERE kode_perusahaan = '{bcode}' AND (no_ord_jl, no_proses_jl) IN ({del_tuples})"
    print("Executing delete for SSI trh_penjualan...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

# B. trd_penjualan
cur = pg_ssi.cursor()
cur.execute("SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
pg_keys_d = set(cur.fetchall())
cur.close()

ch_raw_d = run_ch(f"SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = '{bcode}'")
ch_keys_d = set(tuple(line.split('\t')) for line in ch_raw_d.split('\n') if len(line.split('\t')) >= 4)
extra_trd = ch_keys_d - pg_keys_d
print(f"SSI trd_penjualan extra rows: {len(extra_trd)}")
if extra_trd:
    del_tuples = ", ".join(f"('{r[0]}', '{r[1]}', '{r[2]}', '{r[3]}')" for r in extra_trd)
    del_sql = f"ALTER TABLE dw_erp.trd_penjualan DELETE WHERE kode_perusahaan = '{bcode}' AND (no_ord_jl, no_proses_jl, kode_barang, kode_status_jual) IN ({del_tuples})"
    print("Executing delete for SSI trd_penjualan...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

# C. trd_spb
cur = pg_ssi.cursor()
cur.execute("SELECT no_tran, no_fak_jl, no_packing FROM sch_erp_gudang.trd_spb a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
pg_keys_spb = set(cur.fetchall())
cur.close()

ch_raw_spb = run_ch(f"SELECT no_tran, no_fak_jl, no_packing FROM dw_erp.v_trd_spb WHERE kode_perusahaan = '{bcode}'")
ch_keys_spb = set(tuple(line.split('\t')) for line in ch_raw_spb.split('\n') if len(line.split('\t')) >= 3)
extra_spb = ch_keys_spb - pg_keys_spb
print(f"SSI trd_spb extra rows: {len(extra_spb)}")
if extra_spb:
    del_tuples = ", ".join(f"('{r[0]}', '{r[1]}', '{r[2]}')" for r in extra_spb)
    del_sql = f"ALTER TABLE dw_erp.trd_spb DELETE WHERE kode_perusahaan = '{bcode}' AND (no_tran, no_fak_jl, no_packing) IN ({del_tuples})"
    print("Executing delete for SSI trd_spb...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

pg_ssi.close()

# =========================================================================
# 2. CLEAN MKN (P003)
# =========================================================================
print("\n" + "=" * 60)
print("CLEANING GHOST ROWS IN MKN (P003)")
print("=" * 60)
cid, port, bcode = tunnel_ports['MKN']
cinfo = conns_info[cid]
pg_mkn = psycopg2.connect(host="127.0.0.1", port=port, user=cinfo['username'], password=cinfo['password'], dbname=cinfo['dbname'])

# A. trh_penjualan
cur = pg_mkn.cursor()
cur.execute("SELECT no_ord_jl, no_proses_jl FROM sch_erp_inventory.trh_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_fak_jl) >= 2023")
pg_keys = set(cur.fetchall())
cur.close()

ch_raw = run_ch(f"SELECT no_ord_jl, no_proses_jl FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = '{bcode}'")
ch_keys = set(tuple(line.split('\t')) for line in ch_raw.split('\n') if len(line.split('\t')) >= 2)
extra_trh = ch_keys - pg_keys
print(f"MKN trh_penjualan extra rows: {len(extra_trh)}")
if extra_trh:
    del_tuples = ", ".join(f"('{ord_id}', '{proc_id}')" for ord_id, proc_id in extra_trh)
    del_sql = f"ALTER TABLE dw_erp.trh_penjualan DELETE WHERE kode_perusahaan = '{bcode}' AND (no_ord_jl, no_proses_jl) IN ({del_tuples})"
    print("Executing delete for MKN trh_penjualan...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

# B. trd_penjualan
cur = pg_mkn.cursor()
cur.execute("SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
pg_keys_d = set(cur.fetchall())
cur.close()

ch_raw_d = run_ch(f"SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = '{bcode}'")
ch_keys_d = set(tuple(line.split('\t')) for line in ch_raw_d.split('\n') if len(line.split('\t')) >= 4)
extra_trd = ch_keys_d - pg_keys_d
print(f"MKN trd_penjualan extra rows: {len(extra_trd)}")
if extra_trd:
    del_tuples = ", ".join(f"('{r[0]}', '{r[1]}', '{r[2]}', '{r[3]}')" for r in extra_trd)
    del_sql = f"ALTER TABLE dw_erp.trd_penjualan DELETE WHERE kode_perusahaan = '{bcode}' AND (no_ord_jl, no_proses_jl, kode_barang, kode_status_jual) IN ({del_tuples})"
    print("Executing delete for MKN trd_penjualan...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

# C. trd_pelunasan_piutang
cur = pg_mkn.cursor()
cur.execute("SELECT no_tran, kode_langganan, jenis_bayar, no_bukti FROM sch_erp_ar.trd_pelunasan_piutang a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
pg_keys_pp = set(cur.fetchall())
cur.close()

ch_raw_pp = run_ch(f"SELECT no_tran, kode_langganan, jenis_bayar, no_bukti FROM dw_erp.v_trd_pelunasan_piutang WHERE kode_perusahaan = '{bcode}'")
ch_keys_pp = set(tuple(line.split('\t')) for line in ch_raw_pp.split('\n') if len(line.split('\t')) >= 4)
extra_pp = ch_keys_pp - pg_keys_pp
print(f"MKN trd_pelunasan_piutang extra rows: {len(extra_pp)}")
if extra_pp:
    del_tuples = ", ".join(f"('{r[0]}', '{r[1]}', '{r[2]}', '{r[3]}')" for r in extra_pp)
    del_sql = f"ALTER TABLE dw_erp.trd_pelunasan_piutang DELETE WHERE kode_perusahaan = '{bcode}' AND (no_tran, kode_langganan, jenis_bayar, no_bukti) IN ({del_tuples})"
    print("Executing delete for MKN trd_pelunasan_piutang...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

# D. trd_pelunasan_piutang_faktur
cur = pg_mkn.cursor()
cur.execute("SELECT no_tran, kode_langganan, jenis_bayar, no_bukti, no_fak_jl FROM sch_erp_ar.trd_pelunasan_piutang_faktur a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
pg_keys_ppf = set(cur.fetchall())
cur.close()

ch_raw_ppf = run_ch(f"SELECT no_tran, kode_langganan, jenis_bayar, no_bukti, no_fak_jl FROM dw_erp.v_trd_pelunasan_piutang_faktur WHERE kode_perusahaan = '{bcode}'")
ch_keys_ppf = set(tuple(line.split('\t')) for line in ch_raw_ppf.split('\n') if len(line.split('\t')) >= 5)
extra_ppf = ch_keys_ppf - pg_keys_ppf
print(f"MKN trd_pelunasan_piutang_faktur extra rows: {len(extra_ppf)}")
if extra_ppf:
    del_tuples = ", ".join(f"('{r[0]}', '{r[1]}', '{r[2]}', '{r[3]}', '{r[4]}')" for r in extra_ppf)
    del_sql = f"ALTER TABLE dw_erp.trd_pelunasan_piutang_faktur DELETE WHERE kode_perusahaan = '{bcode}' AND (no_tran, kode_langganan, jenis_bayar, no_bukti, no_fak_jl) IN ({del_tuples})"
    print("Executing delete for MKN trd_pelunasan_piutang_faktur...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

pg_mkn.close()

# =========================================================================
# 3. CLEAN MBI (P201)
# =========================================================================
print("\n" + "=" * 60)
print("CLEANING GHOST ROWS IN MBI (P201)")
print("=" * 60)
cid, port, bcode = tunnel_ports['MBI']
cinfo = conns_info[cid]
pg_mbi = psycopg2.connect(host="127.0.0.1", port=port, user=cinfo['username'], password=cinfo['password'], dbname=cinfo['dbname'])

cur = pg_mbi.cursor()
cur.execute("SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
pg_keys_mbi = set(cur.fetchall())
cur.close()

ch_raw_mbi = run_ch(f"SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = '{bcode}'")
ch_keys_mbi = set(tuple(line.split('\t')) for line in ch_raw_mbi.split('\n') if len(line.split('\t')) >= 4)
extra_mbi = ch_keys_mbi - pg_keys_mbi
print(f"MBI trd_penjualan extra rows: {len(extra_mbi)}")
if extra_mbi:
    del_tuples = ", ".join(f"('{r[0]}', '{r[1]}', '{r[2]}', '{r[3]}')" for r in extra_mbi)
    del_sql = f"ALTER TABLE dw_erp.trd_penjualan DELETE WHERE kode_perusahaan = '{bcode}' AND (no_ord_jl, no_proses_jl, kode_barang, kode_status_jual) IN ({del_tuples})"
    print("Executing delete for MBI trd_penjualan...")
    res = run_ch_exec(del_sql)
    print("Delete result:", res)

pg_mbi.close()

print("\n" + "=" * 60)
print("WAITING FOR MUTATIONS TO COMPLETE")
print("=" * 60)
wait_for_mutations()

print("\n" + "=" * 60)
print("RUNNING OPTIMIZE TABLE FINAL")
print("=" * 60)
tables_to_optimize = ['trh_penjualan', 'trd_penjualan', 'trd_spb', 'trd_pelunasan_piutang', 'trd_pelunasan_piutang_faktur']
for tbl in tables_to_optimize:
    print(f"Optimizing {tbl}...")
    run_ch_exec(f"OPTIMIZE TABLE dw_erp.{tbl} FINAL")

print("\nCleanup script finished successfully!")
