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

def get_pg_count_p001():
    sql = """
    SELECT count(*) FROM sch_erp_inventory.trd_penjualan 
    WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 
      AND no_ord_jl IS NOT NULL 
      AND no_proses_jl IS NOT NULL 
      AND kode_barang IS NOT NULL 
      AND kode_status_jual IS NOT NULL;
    """
    cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return int(out)

def get_pg_count_p011():
    sql = """
    SELECT count(*) FROM sch_erp_inventory.trd_penjualan 
    WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 
      AND no_ord_jl IS NOT NULL 
      AND no_proses_jl IS NOT NULL 
      AND kode_barang IS NOT NULL 
      AND kode_status_jual IS NOT NULL;
    """
    cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d bpidarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return int(out)

print("Checking P001...")
pg1 = get_pg_count_p001()
ch1 = int(run_ch_query("SELECT count() FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'"))
print(f"P001: PG={pg1}, CH={ch1}, Diff={ch1-pg1}")

print("Checking P011...")
pg11 = get_pg_count_p011()
ch11 = int(run_ch_query("SELECT count() FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P011'"))
print(f"P011: PG={pg11}, CH={ch11}, Diff={ch11-pg11}")
