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
    sql = "SELECT count(*) FROM sch_erp_inventory.trd_spb WHERE EXTRACT(YEAR FROM tgl_spb) >= 2023;"
    cmd = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return int(out)

def get_ch_count():
    out = run_ch_query("SELECT count() FROM dw_erp.trd_spb FINAL WHERE is_deleted=0 AND kode_perusahaan='P003'")
    return int(out)

pg_c = get_pg_count()
ch_c = get_ch_count()
print(f"PG: {pg_c}, CH: {ch_c}, Diff: {ch_c - pg_c}")

# Find which one is in CH but not in PG
def get_pg_keys():
    sql = "SELECT concat(no_spb, kode_barang, nip_sales, satuan) FROM sch_erp_inventory.trd_spb WHERE EXTRACT(YEAR FROM tgl_spb) >= 2023;"
    cmd = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return set(out.split('\n'))

def get_ch_keys():
    out = run_ch_query("SELECT concat(no_spb, kode_barang, nip_sales, satuan) FROM dw_erp.trd_spb FINAL WHERE is_deleted=0 AND kode_perusahaan='P003'")
    return set(out.split('\n'))

pg_keys = get_pg_keys()
ch_keys = get_ch_keys()

excess_in_ch = ch_keys - pg_keys
print(f"Excess in CH: {excess_in_ch}")

# Let's get details of the excess row from CH
for e in excess_in_ch:
    if e:
        sql = f"SELECT no_spb, kode_barang, nip_sales, satuan, input_dt, version, is_deleted FROM dw_erp.trd_spb FINAL WHERE concat(no_spb, kode_barang, nip_sales, satuan) = '{e}' AND is_deleted=0 AND kode_perusahaan='P003'"
        out = run_ch_query(sql)
        print(f"Details from CH: {out}")

