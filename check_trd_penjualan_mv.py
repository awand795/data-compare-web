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
        
    sql = "SELECT count(*) FROM sch_erp_inventory.trd_penjualan;"
    # wait, maybe they have a date filter?
    # Let's check the CH materialized view for trd_penjualan first to see if there's a filter.
    cmd = f"PGPASSWORD={pwd} psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(sql)}"
    try:
        out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        return int(out) if out.isdigit() else -1
    except:
        return -1

# Let's quickly get the MV logic for trd_penjualan to see if it has a date filter
mv_sql = run_ch_query("SHOW CREATE TABLE dw_erp.mv_trd_penjualan_cdc_p001_ssi_erp_sch_erp_inventory_trd_penjualan")
has_filter = 'toYear' in mv_sql or 'tgl' in mv_sql
print(f"MV has filter: {has_filter}")

