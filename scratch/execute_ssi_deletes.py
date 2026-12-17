import psycopg2
import urllib.request
import base64
import time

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

print("=== 1. DELETING 1 EXTRA IN TR-SPB-DETAIL ===")
# Extra key: SPKB00526000287 | FJ00526006619 | PSD00526006613
sql_del_spb = "ALTER TABLE dw_erp.trd_spb DELETE WHERE kode_perusahaan='P001' AND no_tran='SPKB00526000287' AND no_fak_jl='FJ00526006619' AND no_packing='PSD00526006613'"
print("Delete trd_spb:", run_ch(sql_del_spb))
# Also delete from raw cdc if present
run_ch("ALTER TABLE dw_erp.cdc_p001_ssi_erp_sch_erp_gudang_trd_spb DELETE WHERE no_tran='SPKB00526000287' AND no_fak_jl='FJ00526006619' AND no_packing='PSD00526006613'")

print("\n=== 2. DELETING 8 EXTRA IN TR-PENJUALAN-HEADER ===")
extra_trh_pairs = [
    ('SO00426000540', 'FS00426000306'),
    ('SO00426000538', 'FS00426000302'),
    ('SO00426000539', 'FS00426000305'),
    ('SO00226003560', 'FS00226002869'),
    ('SO00626004507', 'FS00626003173'),
    ('SO00626004504', 'FS00626003162'),
    ('SO00426000527', 'FS00426000303'),
    ('SO00126010231', 'FS00126009069')
]

cond_pairs = " OR ".join([f"(no_ord_jl='{ord_jl}' AND no_proses_jl='{prs}')" for ord_jl, prs in extra_trh_pairs])
sql_del_trh = f"ALTER TABLE dw_erp.trh_penjualan DELETE WHERE kode_perusahaan='P001' AND ({cond_pairs})"
print("Delete trh_penjualan:", run_ch(sql_del_trh))
run_ch(f"ALTER TABLE dw_erp.cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan DELETE WHERE ({cond_pairs})")

print("\n=== 3. DELETING 40 EXTRA IN TR-PENJUALAN-DETAIL ===")
sql_del_trd = f"ALTER TABLE dw_erp.trd_penjualan DELETE WHERE kode_perusahaan='P001' AND ({cond_pairs})"
print("Delete trd_penjualan:", run_ch(sql_del_trd))
run_ch(f"ALTER TABLE dw_erp.cdc_p001_ssi_erp_sch_erp_inventory_trd_penjualan DELETE WHERE ({cond_pairs})")

print("\n=== 4. WAITING FOR MUTATIONS TO COMPLETE ===")
time.sleep(2)
for table in ['trd_spb', 'trh_penjualan', 'trd_penjualan']:
    for i in range(15):
        mut = run_ch(f"SELECT count(*) FROM system.mutations WHERE database='dw_erp' AND table='{table}' AND is_done=0")
        if mut == '0':
            print(f"Mutations on {table} completed.")
            break
        time.sleep(1)

print("\n=== 5. LIVE VERIFICATION POSTGRES VS CLICKHOUSE ===")
conn_ssi = psycopg2.connect(host='127.0.0.1', port=41648, user='dbadmin', password='SsiJakarta', dbname='ssidarkoerp')
cur_ssi = conn_ssi.cursor()

# TR-PENJUALAN-HEADER
cur_ssi.execute("SELECT count(1) FROM sch_erp_inventory.trh_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_fak_jl) >= 2023")
cnt_pg_trh = cur_ssi.fetchone()[0]
cnt_ch_trh = run_ch("SELECT count(*) FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan='P001'")
print(f"TR-PENJUALAN-HEADER: PG = {cnt_pg_trh}, CH = {cnt_ch_trh} -> Diff = {int(cnt_ch_trh) - cnt_pg_trh}")

# TR-PENJUALAN-DETAIL
cur_ssi.execute("SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_ord_jl) >= 2023")
cnt_pg_trd = cur_ssi.fetchone()[0]
cnt_ch_trd = run_ch("SELECT count(*) FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan='P001'")
print(f"TR-PENJUALAN-DETAIL: PG = {cnt_pg_trd}, CH = {cnt_ch_trd} -> Diff = {int(cnt_ch_trd) - cnt_pg_trd}")

# TR-SPB-DETAIL
cur_ssi.execute("SELECT count(1) FROM sch_erp_gudang.trd_spb a WHERE EXTRACT(YEAR FROM a.input_dt) >= 2023")
cnt_pg_spb = cur_ssi.fetchone()[0]
cnt_ch_spb = run_ch("SELECT count(*) FROM dw_erp.v_trd_spb WHERE kode_perusahaan='P001'")
print(f"TR-SPB-DETAIL:       PG = {cnt_pg_spb}, CH = {cnt_ch_spb} -> Diff = {int(cnt_ch_spb) - cnt_pg_spb}")

conn_ssi.close()
