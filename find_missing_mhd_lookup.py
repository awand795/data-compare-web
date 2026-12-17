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
    sql = "SELECT concat(kode_group_lookup, kode_lookup) FROM sch_erp_system.mhd_lookup;"
    cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return set(out.split('\n'))

def get_ch_keys():
    out = run_ch_query("SELECT concat(kode_group_lookup, kode_lookup) FROM dw_erp.mhd_lookup FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'")
    return set(out.split('\n'))

pg = get_pg_keys()
ch = get_ch_keys()
missing = pg - ch
print(f"Missing in CH: {missing}")
