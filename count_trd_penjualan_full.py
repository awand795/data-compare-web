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
    with urllib.request.urlopen(req) as response:
        return response.read().decode('utf-8').strip()

def get_pg_count():
    sql = """
    SELECT count(*) FROM sch_erp_inventory.trd_penjualan 
    WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 
      AND no_ord_jl IS NOT NULL 
      AND no_proses_jl IS NOT NULL 
      AND kode_barang IS NOT NULL 
      AND kode_status_jual IS NOT NULL;
    """
    cmd = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return int(out)

def get_ch_count():
    out = run_ch_query("SELECT count() FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P003'")
    return int(out)

pg_c = get_pg_count()
ch_c = get_ch_count()
print(f"PG P003 Count: {pg_c}")
print(f"CH P003 Count: {ch_c}")
print(f"Diff: {ch_c - pg_c}")
