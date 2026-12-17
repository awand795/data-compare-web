import subprocess
import urllib.request
import urllib.parse
import shlex
import csv
from io import StringIO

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
        print(f"Error CH Query: {query}")
        return ""

branches = [
    ('P001', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'ssidarkoerp'),
    ('P003', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta', 'mkndarkoerp'),
    ('P011', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'bpidarkoerp')
]

for pt, host, pwd, db in branches:
    print(f"\n--- Processing {pt} ---")
    pg_sql = "SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 AND no_ord_jl IS NOT NULL AND no_proses_jl IS NOT NULL AND kode_barang IS NOT NULL AND kode_status_jual IS NOT NULL;"
    cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(pg_sql)}"
    try:
        pg_out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        pg_keys = set([k for k in pg_out.split('\n') if k])
    except:
        pg_keys = set()
        print(f"Failed to get PG keys for {pt}")

    ch_sql = f"SELECT concat(no_ord_jl, '|', no_proses_jl, '|', kode_barang, '|', kode_status_jual) FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'"
    ch_out = run_ch_query(ch_sql)
    ch_keys = set([k for k in ch_out.split('\n') if k])

    missing_in_ch = pg_keys - ch_keys
    extra_in_ch = ch_keys - pg_keys

    print(f"Missing in CH (need insert): {len(missing_in_ch)}")
    print(f"Extra in CH (need delete): {len(extra_in_ch)}")

    # DELETES (Extra in CH)
    if extra_in_ch:
        print(f"Deleting {len(extra_in_ch)} extra rows from CH for {pt}...")
        for k in extra_in_ch:
            parts = k.split('|')
            if len(parts) == 4:
                del_sql = f"ALTER TABLE dw_erp.trd_penjualan DELETE WHERE kode_perusahaan='{pt}' AND no_ord_jl='{parts[0]}' AND no_proses_jl='{parts[1]}' AND kode_barang='{parts[2]}' AND kode_status_jual='{parts[3]}'"
                run_ch_query(del_sql)

    # INSERTS (Missing in CH)
    if missing_in_ch:
        print(f"Fetching and inserting {len(missing_in_ch)} missing rows for {pt}...")
        cols_raw = run_ch_query("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trd_penjualan' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TSV")
        cols = [c for c in cols_raw.split('\n') if c]
        
        where_conds = []
        for k in missing_in_ch:
            parts = k.split('|')
            if len(parts) == 4:
                where_conds.append(f"(no_ord_jl='{parts[0]}' AND no_proses_jl='{parts[1]}' AND kode_barang='{parts[2]}' AND kode_status_jual='{parts[3]}')")
                
        if where_conds:
            # Chunking just in case there's too many
            chunk_size = 100
            for i in range(0, len(where_conds), chunk_size):
                chunk_conds = where_conds[i:i+chunk_size]
                where_clause = " OR ".join(chunk_conds)
                fetch_sql = f"SELECT {', '.join(cols)} FROM sch_erp_inventory.trd_penjualan WHERE {where_clause};"
                fetch_cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} --csv -c {shlex.quote(fetch_sql)}"
                
                out = subprocess.check_output(fetch_cmd, shell=True).decode('utf-8').strip()
                if out:
                    f = StringIO(out)
                    reader = csv.reader(f)
                    header = next(reader, None)
                    
                    insert_data = []
                    for vals in reader:
                        row = [f"'{pt}'"]
                        for v in vals:
                            if v == '':
                                row.append('NULL')
                            else:
                                v_esc = v.replace("'", "''")
                                row.append(f"'{v_esc}'")
                        row.append('1') # Version = 1
                        row.append('0') # is_deleted = 0
                        insert_data.append("(" + ", ".join(row) + ")")
                        
                    if insert_data:
                        ch_cols_str = "`kode_perusahaan`, " + ", ".join([f"`{c}`" for c in cols]) + ", `version`, `is_deleted`"
                        insert_sql = f"INSERT INTO dw_erp.trd_penjualan ({ch_cols_str}) VALUES " + ", ".join(insert_data)
                        run_ch_query(insert_sql)
        print("Insert completed.")
