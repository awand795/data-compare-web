import subprocess
import urllib.request
import urllib.parse
import shlex

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(
        f"{CH_URL}?query={urllib.parse.quote(query)}%20FORMAT%20TSV",
        method="POST"
    )
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    try:
        with urllib.request.urlopen(req) as response:
            return response.read().decode('utf-8').strip()
    except Exception as e:
        return ""

def get_pg_keys():
    sql = "SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 AND no_ord_jl IS NOT NULL AND no_proses_jl IS NOT NULL AND kode_barang IS NOT NULL AND kode_status_jual IS NOT NULL;"
    cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return set(out.split('\n'))

def get_ch_keys():
    sql = "SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'"
    out = run_ch_query(sql)
    return set(out.split('\n'))

print("Fetching PG keys P001 trd_penjualan...")
pg = get_pg_keys()
print(f"PG count: {len(pg)}")

print("Fetching CH keys P001 trd_penjualan...")
ch = get_ch_keys()
print(f"CH count: {len(ch)}")

missing_in_ch = pg - ch
missing_in_pg = ch - pg

print(f"Missing in CH ({len(missing_in_ch)}):")
for m in list(missing_in_ch)[:10]:
    print("  ", m)

print(f"Missing in PG (Extra in CH) ({len(missing_in_pg)}):")
for m in list(missing_in_pg)[:10]:
    print("  ", m)
