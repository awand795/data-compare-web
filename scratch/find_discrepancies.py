import psycopg2
import urllib.request
import base64
import json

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

print("=========================================================")
print("=== 1. INVESTIGATING MBI (P201) MS-LANGGANAN (+1 in CH) ===")
# Primary key of ms_langganan in ClickHouse
pk_ch = run_ch("SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='ms_langganan' FORMAT TSV")
print("CH ms_langganan PK:", pk_ch)

# Fetch all keys from PG MBI
conn_mbi = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur_mbi = conn_mbi.cursor()

cur_mbi.execute("SELECT kode_langganan FROM sch_erp_system.mhs_langganan")
pg_langganan_mbi = set(r[0] for r in cur_mbi.fetchall())
print("PG MBI total count:", len(pg_langganan_mbi))

# Fetch all keys from CH for P201
ch_out = run_ch("SELECT kode_langganan FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan='P201' AND is_deleted=0 FORMAT TSV")
ch_langganan_mbi = set(ch_out.split('\n')) if ch_out else set()
print("CH P201 total count:", len(ch_langganan_mbi))

diff_in_ch = ch_langganan_mbi - pg_langganan_mbi
diff_in_pg = pg_langganan_mbi - ch_langganan_mbi
print("In CH but NOT in PG (Extra in CH):", diff_in_ch)
print("In PG but NOT in CH (Missing in CH):", diff_in_pg)

if diff_in_ch:
    for k in list(diff_in_ch)[:5]:
        print(f"\nDetails of extra key '{k}' in CH:")
        print(run_ch(f"SELECT * FROM dw_erp.ms_langganan FINAL WHERE kode_perusahaan='P201' AND kode_langganan='{k}' FORMAT Vertical"))
        print(f"Checking '{k}' in PG (all columns):")
        cur_mbi.execute("SELECT * FROM sch_erp_system.mhs_langganan WHERE kode_langganan = %s", (k,))
        row = cur_mbi.fetchone()
        print("PG row exists?", row is not None)

print("\n=========================================================")
print("=== 2. INVESTIGATING MBI (P201) MS-BARANG (-1 in CH) ===")
# PK of ms_barang
pk_barang = run_ch("SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='ms_barang' FORMAT TSV")
print("CH ms_barang PK:", pk_barang)

cur_mbi.execute("SELECT kode_barang FROM sch_erp_system.mhs_barang")
pg_barang_mbi = set(r[0] for r in cur_mbi.fetchall())
print("PG MBI barang count:", len(pg_barang_mbi))

ch_barang_out = run_ch("SELECT kode_barang FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P201' AND is_deleted=0 FORMAT TSV")
ch_barang_mbi = set(ch_barang_out.split('\n')) if ch_barang_out else set()
print("CH P201 barang count:", len(ch_barang_mbi))

diff_barang_in_pg = pg_barang_mbi - ch_barang_mbi
diff_barang_in_ch = ch_barang_mbi - pg_barang_mbi
print("In PG but NOT in CH (Missing in CH):", diff_barang_in_pg)
print("In CH but NOT in PG (Extra in CH):", diff_barang_in_ch)

if diff_barang_in_pg:
    for k in list(diff_barang_in_pg)[:5]:
        print(f"\nDetails of missing barang '{k}' in PG:")
        cur_mbi.execute("SELECT * FROM sch_erp_system.mhs_barang WHERE kode_barang = %s", (k,))
        col_names = [d[0] for d in cur_mbi.description]
        row = cur_mbi.fetchone()
        print(dict(zip(col_names, row)))
        
        print(f"Checking '{k}' in CH (even deleted):")
        print(run_ch(f"SELECT * FROM dw_erp.ms_barang WHERE kode_perusahaan='P201' AND kode_barang='{k}' FORMAT Vertical"))
        print(f"Checking '{k}' in raw CDC table:")
        print(run_ch(f"SELECT * FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_system_mhs_barang WHERE kode_barang='{k}' FORMAT Vertical"))

print("\n=========================================================")
print("=== 3. INVESTIGATING MPI (P203) MS-BARANG (-3 in CH) ===")
conn_mpi = psycopg2.connect(host='127.0.0.1', port=38270, user='dbadmin', password='PosMedan', dbname='tpidarkopos')
cur_mpi = conn_mpi.cursor()

cur_mpi.execute("SELECT kode_barang FROM sch_erp_system.mhs_barang")
pg_barang_mpi = set(r[0] for r in cur_mpi.fetchall())
print("PG MPI barang count:", len(pg_barang_mpi))

ch_barang_mpi_out = run_ch("SELECT kode_barang FROM dw_erp.ms_barang FINAL WHERE kode_perusahaan='P203' AND is_deleted=0 FORMAT TSV")
ch_barang_mpi = set(ch_barang_mpi_out.split('\n')) if ch_barang_mpi_out else set()
print("CH P203 barang count:", len(ch_barang_mpi))

diff_mpi_in_pg = pg_barang_mpi - ch_barang_mpi
diff_mpi_in_ch = ch_barang_mpi - pg_barang_mpi
print("In PG but NOT in CH (Missing in CH):", diff_mpi_in_pg)
print("In CH but NOT in PG (Extra in CH):", diff_mpi_in_ch)

if diff_mpi_in_pg:
    for k in list(diff_mpi_in_pg)[:5]:
        print(f"\nDetails of missing MPI barang '{k}' in PG:")
        cur_mpi.execute("SELECT * FROM sch_erp_system.mhs_barang WHERE kode_barang = %s", (k,))
        col_names = [d[0] for d in cur_mpi.description]
        row = cur_mpi.fetchone()
        print(dict(zip(col_names, row)))
        
        print(f"Checking '{k}' in CH (even deleted):")
        print(run_ch(f"SELECT * FROM dw_erp.ms_barang WHERE kode_perusahaan='P203' AND kode_barang='{k}' FORMAT Vertical"))
        print(f"Checking '{k}' in raw CDC table:")
        print(run_ch(f"SELECT * FROM dw_erp.cdc_p203_mpi_erp_pos_sch_erp_system_mhs_barang WHERE kode_barang='{k}' FORMAT Vertical"))

conn_mbi.close()
conn_mpi.close()
