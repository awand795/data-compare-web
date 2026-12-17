import urllib.request
import base64
import psycopg2

CH_URL = 'http://127.0.0.1:8123/'
CH_AUTH = "Basic " + base64.b64encode(b"default:click!EnergyData@202608").decode("utf-8")

def run_ch(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", CH_AUTH)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.read().decode('utf-8').strip()
    except Exception as e:
        return f"CH ERROR: {e}"

print("=== 1. SHOW CREATE VIEWS IN CLICKHOUSE ===")
print("--- v_trh_penjualan ---")
print(run_ch("SHOW CREATE TABLE dw_erp.v_trh_penjualan FORMAT TSV"))

print("\n--- v_trd_penjualan ---")
print(run_ch("SHOW CREATE TABLE dw_erp.v_trd_penjualan FORMAT TSV"))

print("\n--- v_trd_spb ---")
print(run_ch("SHOW CREATE TABLE dw_erp.v_trd_spb FORMAT TSV"))

print("\n=== 2. CHECK COUNTS DIRECTLY IN CLICKHOUSE FOR P001 ===")
print("v_trh_penjualan (P001):", run_ch("SELECT count(*) FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = 'P001'"))
print("v_trd_penjualan (P001):", run_ch("SELECT count(*) FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P001'"))
print("v_trd_spb (P001):", run_ch("SELECT count(*) FROM dw_erp.v_trd_spb WHERE kode_perusahaan = 'P001'"))

print("\n=== 3. CHECK COUNTS DIRECTLY IN POSTGRES SSI (PORT 41648) ===")
conn_ssi = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur_ssi = conn_ssi.cursor()

cur_ssi.execute("SELECT count(1) FROM sch_erp_inventory.trh_penjualan a WHERE EXTRACT (YEAR FROM a.tgl_fak_jl) >= 2023")
print("PG trh_penjualan (>= 2023):", cur_ssi.fetchone()[0])

cur_ssi.execute("SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT (YEAR FROM a.tgl_ord_jl) >= 2023")
print("PG trd_penjualan (>= 2023):", cur_ssi.fetchone()[0])

cur_ssi.execute("SELECT count(1) FROM sch_erp_gudang.trd_spb a WHERE EXTRACT (YEAR FROM a.input_dt) >= 2023")
print("PG trd_spb (>= 2023):", cur_ssi.fetchone()[0])

conn_ssi.close()
