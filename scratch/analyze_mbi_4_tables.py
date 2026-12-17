import subprocess

remote_code = r'''import psycopg2, subprocess

PG_HOST = '127.0.0.1'
PG_PORT = 35190
PG_USER = 'dbadmin'
PG_PASS = 'PosMedan'
PG_DB = 'mbidarkopos'

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

conn_pg = psycopg2.connect(host=PG_HOST, port=PG_PORT, user=PG_USER, password=PG_PASS, dbname=PG_DB)
cur_pg = conn_pg.cursor()

print("==================================================")
print("=== 1. ANALYZING MS-LANGGANAN (TGT lebih 1) ===")
print("==================================================")
# Target PK: kode_langganan
ch_langganan_cnt = run_ch("SELECT count() FROM v_ms_langganan WHERE kode_perusahaan = 'P201'")
cur_pg.execute("SELECT count(1) FROM sch_erp_system.mhs_langganan")
pg_langganan_cnt = cur_pg.fetchone()[0]
print(f"PG count: {pg_langganan_cnt}, CH count: {ch_langganan_cnt} (Diff: {int(ch_langganan_cnt) - pg_langganan_cnt})")

# Find excess in ClickHouse
ch_pks_sql = "SELECT kode_langganan FROM v_ms_langganan WHERE kode_perusahaan = 'P201'"
ch_pks = set(run_ch(ch_pks_sql).splitlines())

cur_pg.execute("SELECT kode_langganan FROM sch_erp_system.mhs_langganan")
pg_pks = set(r[0] for r in cur_pg.fetchall())

excess_langganan = ch_pks - pg_pks
missing_langganan = pg_pks - ch_pks
print("Excess in CH:", excess_langganan)
print("Missing in CH:", missing_langganan)
if excess_langganan:
    for k in excess_langganan:
        row_info = run_ch(f"SELECT * FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan = 'P201' AND kode_langganan = '{k}' FORMAT Vertical")
        print(f"--- Details for excess {k} in CH:\n{row_info}\n")


print("\n==================================================")
print("=== 2. ANALYZING TR-PENJUALAN-HEADER (TGT lebih 1) ===")
print("==================================================")
ch_trh_cnt = run_ch("SELECT count() FROM v_trh_penjualan WHERE kode_perusahaan = 'P201'")
cur_pg.execute("SELECT count(1) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023")
pg_trh_cnt = cur_pg.fetchone()[0]
print(f"PG count: {pg_trh_cnt}, CH count: {ch_trh_cnt} (Diff: {int(ch_trh_cnt) - pg_trh_cnt})")

ch_trh_pks = set(run_ch("SELECT concat(no_ord_jl, '||', no_proses_jl) FROM v_trh_penjualan WHERE kode_perusahaan = 'P201'").splitlines())
cur_pg.execute("SELECT concat(no_ord_jl, '||', no_proses_jl) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023")
pg_trh_pks = set(r[0] for r in cur_pg.fetchall())

excess_trh = ch_trh_pks - pg_trh_pks
missing_trh = pg_trh_pks - ch_trh_pks
print("Excess in CH:", excess_trh)
print("Missing in CH:", missing_trh)
if excess_trh:
    for k in excess_trh:
        ord_no, proc_no = k.split('||')
        row_info = run_ch(f"SELECT no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl, tgl_ord_jl, is_deleted, sync_dt FROM dw_erp.trh_penjualan FINAL WHERE kode_perusahaan = 'P201' AND no_ord_jl = '{ord_no}' AND no_proses_jl = '{proc_no}' FORMAT Vertical")
        print(f"--- Details for excess {k} in CH:\n{row_info}\n")
        cur_pg.execute(f"SELECT no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl FROM sch_erp_inventory.trh_penjualan WHERE no_ord_jl = '{ord_no}' AND no_proses_jl = '{proc_no}'")
        print("In PG without date filter:", cur_pg.fetchall())


print("\n==================================================")
print("=== 3. ANALYZING TRM-HARGA-POKOK-TRAN (TGT lebih 3) ===")
print("==================================================")
ch_hp_cnt = run_ch("SELECT count() FROM v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'")
cur_pg.execute("SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran WHERE EXTRACT(YEAR FROM tgl_acc) >= 2023")
pg_hp_cnt = cur_pg.fetchone()[0]
print(f"PG count: {pg_hp_cnt}, CH count: {ch_hp_cnt} (Diff: {int(ch_hp_cnt) - pg_hp_cnt})")

ch_hp_pks = set(run_ch("SELECT concat(kode_tran, '||', no_tran, '||', no_ref, '||', kode_cabang, '||', kode_barang) FROM v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'").splitlines())
cur_pg.execute("SELECT concat(kode_tran, '||', no_tran, '||', no_ref, '||', kode_cabang, '||', kode_barang) FROM sch_erp_inventory.trm_harga_pokok_tran WHERE EXTRACT(YEAR FROM tgl_acc) >= 2023")
pg_hp_pks = set(r[0] for r in cur_pg.fetchall())

excess_hp = ch_hp_pks - pg_hp_pks
missing_hp = pg_hp_pks - ch_hp_pks
print("Excess in CH:", excess_hp)
print("Missing in CH:", missing_hp)
if excess_hp:
    for k in list(excess_hp)[:3]:
        parts = k.split('||')
        row_info = run_ch(f"SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang, tgl_acc, is_deleted, sync_dt FROM dw_erp.trm_harga_pokok_tran FINAL WHERE kode_perusahaan = 'P201' AND kode_tran = '{parts[0]}' AND no_tran = '{parts[1]}' AND no_ref = '{parts[2]}' AND kode_cabang = '{parts[3]}' AND kode_barang = '{parts[4]}' FORMAT Vertical")
        print(f"--- Details for excess {k} in CH:\n{row_info}\n")
        cur_pg.execute(f"SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang, tgl_acc FROM sch_erp_inventory.trm_harga_pokok_tran WHERE kode_tran = '{parts[0]}' AND no_tran = '{parts[1]}' AND no_ref = '{parts[2]}' AND kode_cabang = '{parts[3]}' AND kode_barang = '{parts[4]}'")
        print("In PG without date filter:", cur_pg.fetchall())


print("\n==================================================")
print("=== 4. ANALYZING TR-PENJUALAN-DETAIL (TGT lebih 33) ===")
print("==================================================")
ch_trd_cnt = run_ch("SELECT count() FROM v_trd_penjualan WHERE kode_perusahaan = 'P201'")
cur_pg.execute("SELECT count(1) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023")
pg_trd_cnt = cur_pg.fetchone()[0]
print(f"PG count: {pg_trd_cnt}, CH count: {ch_trd_cnt} (Diff: {int(ch_trd_cnt) - pg_trd_cnt})")

ch_trd_pks = set(run_ch("SELECT concat(no_ord_jl, '||', no_proses_jl, '||', kode_barang, '||', kode_status_jual) FROM v_trd_penjualan WHERE kode_perusahaan = 'P201'").splitlines())
cur_pg.execute("SELECT concat(no_ord_jl, '||', no_proses_jl, '||', kode_barang, '||', kode_status_jual) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023")
pg_trd_pks = set(r[0] for r in cur_pg.fetchall())

excess_trd = ch_trd_pks - pg_trd_pks
missing_trd = pg_trd_pks - ch_trd_pks
print("Excess count in CH:", len(excess_trd))
print("Missing count in CH:", len(missing_trd))
if excess_trd:
    sample = list(excess_trd)[:5]
    print("Sample excess in CH:", sample)
    for k in sample:
        parts = k.split('||')
        row_info = run_ch(f"SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual, tgl_ord_jl, is_deleted, sync_dt FROM dw_erp.trd_penjualan FINAL WHERE kode_perusahaan = 'P201' AND no_ord_jl = '{parts[0]}' AND no_proses_jl = '{parts[1]}' AND kode_barang = '{parts[2]}' AND kode_status_jual = '{parts[3]}' FORMAT Vertical")
        print(f"--- Details for excess {k} in CH:\n{row_info}\n")
        cur_pg.execute(f"SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual, tgl_ord_jl FROM sch_erp_inventory.trd_penjualan WHERE no_ord_jl = '{parts[0]}' AND no_proses_jl = '{parts[1]}' AND kode_barang = '{parts[2]}' AND kode_status_jual = '{parts[3]}'")
        print("In PG without date filter:", cur_pg.fetchall())

cur_pg.close()
conn_pg.close()
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
import sys
sys.stdout.reconfigure(encoding='utf-8')
with open("scratch/mbi_analysis_output.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print("Saved analysis to scratch/mbi_analysis_output.txt")
print(res.stdout[:1500])
