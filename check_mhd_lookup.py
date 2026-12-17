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

# mhd_lookup is usually in sch_erp_system or public. Let's try sch_erp_system.mhd_lookup
def get_pg_count(pt, host, pwd, db):
    sql = "SELECT count(*) FROM sch_erp_system.mhd_lookup;"
    cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(sql)}"
    try:
        out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        return int(out) if out.isdigit() else -1
    except:
        return -1

branches = [
    ('P001', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'ssidarkoerp'),
    ('P003', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta', 'mkndarkoerp'),
    ('P011', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'bpidarkoerp'),
]

for pt, host, pwd, db in branches:
    pg = get_pg_count(pt, host, pwd, db)
    ch = int(run_ch_query(f"SELECT count() FROM dw_erp.mhd_lookup FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'"))
    print(f"Checking {pt}... PG: {pg}, CH: {ch}, Diff: {ch - pg}")

