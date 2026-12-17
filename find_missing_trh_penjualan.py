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

def get_pg_keys():
    sql = "SELECT concat(no_ord_jl, no_proses_jl) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023;"
    cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return set(out.split('\n'))

def get_ch_keys():
    out = run_ch_query("SELECT concat(no_ord_jl, no_proses_jl) FROM dw_erp.trh_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'")
    return set(out.split('\n'))

pg_keys = get_pg_keys()
ch_keys = get_ch_keys()

missing_in_ch = pg_keys - ch_keys
print(f"Missing in CH: {missing_in_ch}")

# Let's get the details of the missing row from PG
for m in missing_in_ch:
    if m:
        # Since it's concatenated without a separator, we can just use the same concat filter
        sql = f"SELECT no_ord_jl, no_proses_jl, tgl_fak_jl, input_dt, update_dt FROM sch_erp_inventory.trh_penjualan WHERE concat(no_ord_jl, no_proses_jl) = '{m}';"
        cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -F ',' -c {shlex.quote(sql)}"
        out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        print(f"Details from PG: {out}")
