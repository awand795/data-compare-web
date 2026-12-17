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

# 1. TRH
cur_ssi.execute("SELECT concat(no_ord_jl, '|', no_proses_jl) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023")
pg_trh = set(r[0] for r in cur_ssi.fetchall())
ch_trh_raw = run_ch("SELECT concat(no_ord_jl, '|', no_proses_jl) FROM dw_erp.trh_penjualan FINAL WHERE kode_perusahaan='P001' AND is_deleted=0 AND toYear(tgl_fak_jl) >= 2023 FORMAT TSV")
ch_trh = set(ch_trh_raw.split('\n')) if ch_trh_raw else set()

print(f"TRH Counts -> PG: {len(pg_trh)}, CH: {len(ch_trh)}, Diff (CH-PG): {len(ch_trh) - len(pg_trh)}")
print("Extra in CH (TRH):", ch_trh - pg_trh)
print("Missing in CH (TRH):", pg_trh - ch_trh)

# 2. TRD
cur_ssi.execute("SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023")
pg_trd = set(r[0] for r in cur_ssi.fetchall())
ch_trd_raw = run_ch("SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM dw_erp.trd_penjualan FINAL WHERE kode_perusahaan='P001' AND is_deleted=0 AND toYear(tgl_ord_jl) >= 2023 FORMAT TSV")
ch_trd = set(ch_trd_raw.split('\n')) if ch_trd_raw else set()

print(f"\nTRD Counts -> PG: {len(pg_trd)}, CH: {len(ch_trd)}, Diff (CH-PG): {len(ch_trd) - len(pg_trd)}")
extra_trd = ch_trd - pg_trd
print(f"Extra in CH (TRD count: {len(extra_trd)}):", extra_trd)
print(f"Missing in CH (TRD count: {len(pg_trd - ch_trd)}):", pg_trd - ch_trd)

# For each extra TRH, inspect in PG:
for k in ch_trh - pg_trh:
    ord_jl, prs = k.split('|')
    print(f"\nInvestigating extra TRH {ord_jl} | {prs}:")
    cur_ssi.execute("SELECT no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl, input_by, input_dt, update_by, update_dt FROM sch_erp_inventory.trh_penjualan WHERE no_ord_jl=%s", (ord_jl,))
    rows = cur_ssi.fetchall()
    print("In PG by no_ord_jl:", rows)
    
    # Check in raw CDC
    print("In raw CDC:")
    print(run_ch(f"SELECT no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl, is_deleted, version FROM dw_erp.cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan WHERE no_ord_jl='{ord_jl}' FORMAT TSVWithNames"))

conn_ssi.close()
