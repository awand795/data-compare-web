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

# Check PKs in CH
print("PK of trd_spb:", run_ch("SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='trd_spb' FORMAT TSV"))
print("PK of trh_penjualan:", run_ch("SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='trh_penjualan' FORMAT TSV"))
print("PK of trd_penjualan:", run_ch("SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='trd_penjualan' FORMAT TSV"))

conn_ssi = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur_ssi = conn_ssi.cursor()

print("\n=======================================================")
print("=== 1. FINDING EXTRA IN TR-SPB-DETAIL (1 extra) ===")
# PK: no_tran, no_fak_jl, no_packing
cur_ssi.execute("SELECT concat(no_tran, '|', no_fak_jl, '|', no_packing) FROM sch_erp_gudang.trd_spb WHERE EXTRACT(YEAR FROM input_dt) >= 2023")
pg_spb = set(r[0] for r in cur_ssi.fetchall())

ch_spb_raw = run_ch("SELECT concat(no_tran, '|', no_fak_jl, '|', no_packing) FROM dw_erp.trd_spb FINAL WHERE kode_perusahaan='P001' AND is_deleted=0 AND toYear(input_dt) >= 2023 FORMAT TSV")
ch_spb = set(ch_spb_raw.split('\n')) if ch_spb_raw else set()

extra_spb = ch_spb - pg_spb
missing_spb = pg_spb - ch_spb
print("Extra SPB in CH:", len(extra_spb), extra_spb)
print("Missing SPB in CH:", len(missing_spb), missing_spb)

for k in extra_spb:
    parts = k.split('|')
    print(f"\nDetails of extra SPB {k}:")
    print(run_ch(f"SELECT * FROM dw_erp.trd_spb FINAL WHERE kode_perusahaan='P001' AND no_tran='{parts[0]}' AND no_fak_jl='{parts[1]}' AND no_packing='{parts[2]}' FORMAT Vertical"))
    cur_ssi.execute("SELECT * FROM sch_erp_gudang.trd_spb WHERE no_tran=%s AND no_fak_jl=%s AND no_packing=%s", (parts[0], parts[1], parts[2]))
    print("Exists in PG?", cur_ssi.fetchone() is not None)

print("\n=======================================================")
print("=== 2. FINDING EXTRA IN TR-PENJUALAN-HEADER (8 extra) ===")
# PK: no_ord_jl, no_proses_jl
cur_ssi.execute("SELECT concat(no_ord_jl, '|', no_proses_jl) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023")
pg_trh = set(r[0] for r in cur_ssi.fetchall())

ch_trh_raw = run_ch("SELECT concat(no_ord_jl, '|', no_proses_jl) FROM dw_erp.trh_penjualan FINAL WHERE kode_perusahaan='P001' AND is_deleted=0 AND toYear(tgl_fak_jl) >= 2023 FORMAT TSV")
ch_trh = set(ch_trh_raw.split('\n')) if ch_trh_raw else set()

extra_trh = ch_trh - pg_trh
missing_trh = pg_trh - ch_trh
print("Extra TRH in CH:", len(extra_trh), extra_trh)
print("Missing TRH in CH:", len(missing_trh), missing_trh)

for k in extra_trh:
    parts = k.split('|')
    print(f"\nDetails of extra TRH {k}:")
    print(run_ch(f"SELECT kode_perusahaan, no_ord_jl, no_fak_jl, tgl_fak_jl, no_proses_jl, batal_fak, input_by, input_dt, sync_dt, is_deleted FROM dw_erp.trh_penjualan FINAL WHERE kode_perusahaan='P001' AND no_ord_jl='{parts[0]}' AND no_proses_jl='{parts[1]}' FORMAT Vertical"))
    cur_ssi.execute("SELECT no_ord_jl, no_fak_jl, tgl_fak_jl, no_proses_jl FROM sch_erp_inventory.trh_penjualan WHERE no_ord_jl=%s AND no_proses_jl=%s", (parts[0], parts[1]))
    row = cur_ssi.fetchone()
    print("Exists in PG with any date?", row)

print("\n=======================================================")
print("=== 3. FINDING EXTRA IN TR-PENJUALAN-DETAIL (40 extra) ===")
# PK: no_ord_jl, no_proses_jl, kode_barang, kode_status_jual
cur_ssi.execute("SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023")
pg_trd = set(r[0] for r in cur_ssi.fetchall())

ch_trd_raw = run_ch("SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM dw_erp.trd_penjualan FINAL WHERE kode_perusahaan='P001' AND is_deleted=0 AND toYear(tgl_ord_jl) >= 2023 FORMAT TSV")
ch_trd = set(ch_trd_raw.split('\n')) if ch_trd_raw else set()

extra_trd = ch_trd - pg_trd
missing_trd = pg_trd - ch_trd
print("Extra TRD in CH count:", len(extra_trd))
print("Missing TRD in CH count:", len(missing_trd))

print("Sample extra TRD keys:", list(extra_trd)[:10])

# Check if extra TRD belong to the extra TRH!
extra_trh_no_ord = set(k.split('|')[0] for k in extra_trh)
trd_from_extra_trh = [k for k in extra_trd if k.split('|')[0] in extra_trh_no_ord]
print(f"How many of the {len(extra_trd)} extra TRD belong to the {len(extra_trh)} extra TRH orders?", len(trd_from_extra_trh))

conn_ssi.close()
