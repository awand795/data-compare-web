import psycopg2
import urllib.request
import base64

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

conn_ssi = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur_ssi = conn_ssi.cursor()

print("=== 1. FIND THE NEW 1 EXTRA TRH & 2 EXTRA TRD ===")
# TRH
cur_ssi.execute("SELECT concat(no_ord_jl, '|', no_proses_jl) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023")
pg_trh = set(r[0] for r in cur_ssi.fetchall())
ch_trh_raw = run_ch("SELECT concat(no_ord_jl, '|', no_proses_jl) FROM dw_erp.trh_penjualan FINAL WHERE kode_perusahaan='P001' AND is_deleted=0 AND toYear(tgl_fak_jl) >= 2023 FORMAT TSV")
ch_trh = set(ch_trh_raw.split('\n')) if ch_trh_raw else set()

new_extra_trh = ch_trh - pg_trh
print("New extra TRH in CH:", new_extra_trh)

# TRD
cur_ssi.execute("SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023")
pg_trd = set(r[0] for r in cur_ssi.fetchall())
ch_trd_raw = run_ch("SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM dw_erp.trd_penjualan FINAL WHERE kode_perusahaan='P001' AND is_deleted=0 AND toYear(tgl_ord_jl) >= 2023 FORMAT TSV")
ch_trd = set(ch_trd_raw.split('\n')) if ch_trd_raw else set()

new_extra_trd = ch_trd - pg_trd
print("New extra TRD in CH:", new_extra_trd)

if new_extra_trh:
    for k in new_extra_trh:
        ord_jl, prs = k.split('|')
        print(f"\nDetails of {k} in dw_erp.trh_penjualan:")
        print(run_ch(f"SELECT * FROM dw_erp.trh_penjualan WHERE kode_perusahaan='P001' AND no_ord_jl='{ord_jl}' AND no_proses_jl='{prs}' FORMAT Vertical"))
        print(f"Details of {k} in raw CDC table:")
        print(run_ch(f"SELECT * FROM dw_erp.cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan WHERE no_ord_jl='{ord_jl}' AND no_proses_jl='{prs}' FORMAT Vertical"))

print("\n=== 2. SHOW CREATE MV FOR TRH & TRD PENJUALAN ===")
print("MV for trh_penjualan:")
print(run_ch("SHOW CREATE TABLE dw_erp.mv_trh_penjualan_cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan FORMAT TSV"))

print("\nMV for trd_penjualan:")
print(run_ch("SHOW CREATE TABLE dw_erp.mv_trd_penjualan_cdc_p001_ssi_erp_sch_erp_inventory_trd_penjualan FORMAT TSV"))

conn_ssi.close()
