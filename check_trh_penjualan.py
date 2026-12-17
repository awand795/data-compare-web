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
        return "-1"

def get_pg_count(pt):
    if pt == 'P001':
        db, host, pwd = 'ssidarkoerp', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta'
    elif pt == 'P003':
        db, host, pwd = 'mkndarkoerp', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta'
    elif pt == 'P011':
        db, host, pwd = 'bpidarkoerp', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta'
        
    sql = "SELECT count(*) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023;"
    cmd = f"PGPASSWORD={pwd} psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(sql)}"
    try:
        out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        return int(out) if out.isdigit() else -1
    except:
        return -1

def get_ch_count(pt):
    out = run_ch_query(f"SELECT count() FROM dw_erp.trh_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'")
    try:
        return int(out)
    except:
        return -1

pts = ['P001', 'P003', 'P011']
print(f"{'PT':<5} | {'PG COUNT':<10} | {'CH COUNT':<10} | {'DIFF':<10}")
print("-" * 45)
for pt in pts:
    ch_c = get_ch_count(pt)
    pg_c = get_pg_count(pt)
    diff = ch_c - pg_c
    print(f"{pt:<5} | {pg_c:<10} | {ch_c:<10} | {diff:<10}")
