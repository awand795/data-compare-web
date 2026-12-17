import subprocess
import urllib.request
import urllib.parse
import shlex
import csv
from io import StringIO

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
    sql = "SELECT concat(no_ord_jl, kode_barang, urutan_input) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023;"
    cmd = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return set(out.split('\n'))

def get_ch_keys():
    # What are the PKs for trd_penjualan? Usually no_ord_jl, kode_barang, and maybe urutan_input or no_proses_jl
    out = run_ch_query("SELECT concat(no_ord_jl, kode_barang, urutan_input) FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P003'")
    return set(out.split('\n'))

print("Fetching PG keys...")
pg_keys = get_pg_keys()
print(f"PG count: {len(pg_keys)}")

print("Fetching CH keys...")
ch_keys = get_ch_keys()
print(f"CH count: {len(ch_keys)}")

missing = pg_keys - ch_keys
print(f"Missing in CH: {missing}")
