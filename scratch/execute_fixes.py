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

print("===================================================================")
print("=== 1. FIXING MS-LANGGANAN IN MBI (DELETE CS20250000065227) ===")
# Check in raw CDC
print("In raw CDC before:", run_ch("SELECT count(*) FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_system_mhs_langganan WHERE kode_langganan='CS20250000065227'"))
print("In ms_langganan before:", run_ch("SELECT count(*) FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan='P201' AND kode_langganan='CS20250000065227' AND is_deleted=0"))

# Delete from raw CDC
run_ch("ALTER TABLE dw_erp.cdc_p201_mbi_erp_pos_sch_erp_system_mhs_langganan DELETE WHERE kode_langganan='CS20250000065227'")
# Delete from target ms_langganan
run_ch("ALTER TABLE dw_erp.ms_langganan DELETE WHERE kode_perusahaan='P201' AND kode_langganan='CS20250000065227'")

# Wait a moment for mutations to finish
time.sleep(2)
for i in range(10):
    mut = run_ch("SELECT count(*) FROM system.mutations WHERE database='dw_erp' AND table='ms_langganan' AND is_done=0")
    if mut == '0':
        break
    time.sleep(1)

print("In ms_langganan after delete:", run_ch("SELECT count(*) FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan='P201' AND kode_langganan='CS20250000065227' AND is_deleted=0"))
ch_lgn_cnt = run_ch("SELECT count(*) FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan='P201' AND is_deleted=0")
print(f"MBI MS-LANGGANAN Final Count in ClickHouse: {ch_lgn_cnt}")

print("\n===================================================================")
print("=== 2. FIXING MS-BARANG IN MBI (INSERT BDL-HGP-18318K66V00) ===")
# Connect to Postgres MBI
conn_mbi = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur_mbi = conn_mbi.cursor()

# Get columns in cdc_p201_mbi_erp_pos_sch_erp_system_mhs_barang
cols_cdc_raw = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='cdc_p201_mbi_erp_pos_sch_erp_system_mhs_barang' AND name NOT IN ('version', 'is_deleted') FORMAT TSV").split('\n')
cols_cdc = [c.strip() for c in cols_cdc_raw if c.strip()]

cur_mbi.execute(f"SELECT {', '.join(cols_cdc)} FROM sch_erp_system.mhs_barang WHERE kode_barang = 'BDL-HGP-18318K66V00'")
row_mbi = cur_mbi.fetchone()

# Format values for ClickHouse insert
def format_val(v):
    if v is None:
        return 'NULL'
    if isinstance(v, bool):
        return '1' if v else '0'
    if isinstance(v, (int, float)):
        return str(v)
    v_str = str(v).replace("'", "''")
    return f"'{v_str}'"

row_vals = [format_val(v) for v in row_mbi]
# Add version, is_deleted
curr_ver = int(time.time() * 1000)
row_vals.extend([str(curr_ver), '0'])

cols_str = ', '.join([f"`{c}`" for c in cols_cdc] + ['`version`', '`is_deleted`'])
vals_str = ', '.join(row_vals)

insert_cdc_sql = f"INSERT INTO dw_erp.cdc_p201_mbi_erp_pos_sch_erp_system_mhs_barang ({cols_str}) VALUES ({vals_str})"
res_ins = run_ch(insert_cdc_sql)
print("Insert into raw CDC MBI result:", res_ins)

# Check if ms_barang got it via MV
time.sleep(1)
ch_brg_check = run_ch("SELECT count(*) FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P201' AND kode_barang='BDL-HGP-18318K66V00' AND is_deleted=0")
print("Check in dw_erp.ms_barang via MV:", ch_brg_check)
if ch_brg_check == '0':
    # Insert directly into ms_barang
    cols_mb_raw = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='ms_barang' AND name NOT IN ('kode_perusahaan', 'transfer_dt', 'sync_dt', 'version', 'is_deleted') FORMAT TSV").split('\n')
    cols_mb = [c.strip() for c in cols_mb_raw if c.strip()]
    cur_mbi.execute(f"SELECT {', '.join(cols_mb)} FROM sch_erp_system.mhs_barang WHERE kode_barang = 'BDL-HGP-18318K66V00'")
    row_mb_pg = cur_mbi.fetchone()
    vals_mb = ["'P201'"] + [format_val(v) for v in row_mb_pg] + [str(curr_ver), '0']
    cols_mb_str = '`kode_perusahaan`, ' + ', '.join([f"`{c}`" for c in cols_mb]) + ', `version`, `is_deleted`'
    run_ch(f"INSERT INTO dw_erp.ms_barang ({cols_mb_str}) VALUES ({', '.join(vals_mb)})")
    print("Direct insert into ms_barang done.")

ch_brg_cnt = run_ch("SELECT count(*) FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P201' AND is_deleted=0")
print(f"MBI MS-BARANG Final Count in ClickHouse: {ch_brg_cnt}")
conn_mbi.close()

print("\n===================================================================")
print("=== 3. FIXING MS-BARANG IN MPI (INSERT 3 MISSING ITEMS) ===")
conn_mpi = psycopg2.connect(host='127.0.0.1', port=38270, user='dbadmin', password='PosMedan', dbname='tpidarkopos')
cur_mpi = conn_mpi.cursor()

mpi_missing = ['FC199', 'BL-HK-255/45-19-IHO1A-ION-Z', 'SP-DNFIL-DXE-1024']
cols_cdc_mpi_raw = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='cdc_p203_mpi_erp_pos_sch_erp_system_mhs_barang' AND name NOT IN ('version', 'is_deleted') FORMAT TSV").split('\n')
cols_cdc_mpi = [c.strip() for c in cols_cdc_mpi_raw if c.strip()]

for kb in mpi_missing:
    cur_mpi.execute(f"SELECT {', '.join(cols_cdc_mpi)} FROM sch_erp_system.mhs_barang WHERE kode_barang = %s", (kb,))
    row_mpi = cur_mpi.fetchone()
    row_vals = [format_val(v) for v in row_mpi] + [str(int(time.time() * 1000)), '0']
    cols_str = ', '.join([f"`{c}`" for c in cols_cdc_mpi] + ['`version`', '`is_deleted`'])
    vals_str = ', '.join(row_vals)
    res_ins = run_ch(f"INSERT INTO dw_erp.cdc_p203_mpi_erp_pos_sch_erp_system_mhs_barang ({cols_str}) VALUES ({vals_str})")
    print(f"Insert {kb} into raw CDC MPI result:", res_ins)

time.sleep(1)
for kb in mpi_missing:
    chk = run_ch(f"SELECT count(*) FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P203' AND kode_barang='{kb}' AND is_deleted=0")
    print(f"Check {kb} in dw_erp.ms_barang:", chk)

ch_mpi_cnt = run_ch("SELECT count(*) FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P203' AND is_deleted=0")
print(f"MPI MS-BARANG Final Count in ClickHouse: {ch_mpi_cnt}")
conn_mpi.close()

print("\n===================================================================")
print("=== 4. SUMMARY COMPARISON ===")
# MBI Langganan
print("MBI MS-LANGGANAN: PG 383948 vs CH", run_ch("SELECT count(*) FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan='P201' AND is_deleted=0"))
# MBI Barang
print("MBI MS-BARANG:    PG 76725  vs CH", run_ch("SELECT count(*) FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P201' AND is_deleted=0"))
# MPI Barang
print("MPI MS-BARANG:    PG 12762  vs CH", run_ch("SELECT count(*) FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P203' AND is_deleted=0"))
