import subprocess
import urllib.request
import urllib.parse
import shlex
import time

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(
        CH_URL,
        data=query.encode('utf-8'),
        method="POST"
    )
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    try:
        with urllib.request.urlopen(req) as response:
            return response.read().decode('utf-8').strip()
    except Exception as e:
        return "0"

branches = [
    ('P001', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'ssidarkoerp'),
    ('P003', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta', 'mkndarkoerp'),
    ('P011', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'bpidarkoerp')
]

tables = [
    ("trh_penjualan", "sch_erp_inventory.trh_penjualan", "EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 AND no_ord_jl IS NOT NULL AND no_proses_jl IS NOT NULL AND kode_status_jual IS NOT NULL"),
    ("trd_penjualan", "sch_erp_inventory.trd_penjualan", "EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 AND no_ord_jl IS NOT NULL AND no_proses_jl IS NOT NULL AND kode_barang IS NOT NULL AND kode_status_jual IS NOT NULL"),
    ("trh_spb", "sch_erp_inventory.trh_spb", "EXTRACT(YEAR FROM tgl_tran) >= 2023 AND no_tran IS NOT NULL"),
    ("trd_spb", "sch_erp_inventory.trd_spb", "EXTRACT(YEAR FROM tgl_tran) >= 2023 AND no_tran IS NOT NULL AND kode_barang IS NOT NULL"),
    ("trh_sales_order", "sch_erp_inventory.trh_sales_order", "EXTRACT(YEAR FROM tgl_order) >= 2023 AND no_order IS NOT NULL"),
    ("trd_sales_order", "sch_erp_inventory.trd_sales_order", "EXTRACT(YEAR FROM tgl_order) >= 2023 AND no_order IS NOT NULL AND kode_barang IS NOT NULL"),
    ("trh_pelunasan_piutang", "sch_erp_finance.trh_pelunasan_piutang", "EXTRACT(YEAR FROM tgl_tran) >= 2023 AND no_tran IS NOT NULL"),
    ("trd_pelunasan_piutang", "sch_erp_finance.trd_pelunasan_piutang", "EXTRACT(YEAR FROM tgl_tran) >= 2023 AND no_tran IS NOT NULL AND no_ref IS NOT NULL"),
]

for pt, host, pwd, db in branches:
    print(f"\n--- BRANCH {pt} ---")
    for tbl, pg_tbl, cond in tables:
        sql = f"SELECT count(*) FROM {pg_tbl} WHERE {cond};"
        cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(sql)}"
        proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if proc.returncode == 0:
            pg_c = int(proc.stdout.strip()) if proc.stdout.strip().isdigit() else 0
        else:
            print(f"Error querying {pg_tbl} in {db}: {proc.stderr.strip()}")
            pg_c = 0
            
        ch_sql = f"SELECT count() FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'"
        ch_out = run_ch_query(ch_sql)
        ch_c = int(ch_out) if ch_out.isdigit() else 0
        
        diff = ch_c - pg_c
        if diff != 0:
            print(f"[{tbl}] PG: {pg_c}, CH: {ch_c} -> DIFF: {diff} ⚠️")
        else:
            print(f"[{tbl}] OK (0)")
