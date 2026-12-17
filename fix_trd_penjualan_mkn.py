import subprocess
import urllib.request
import shlex
import csv
from io import StringIO
import re
import time

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    with urllib.request.urlopen(req) as response: return response.read().decode('utf-8').strip()

pt = 'P003'
host = 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com'
pwd = 'MknJakarta'
db = 'mkndarkoerp'
tbl = 'trd_penjualan'
schema = 'sch_erp_inventory'

pks = ['no_ord_jl', 'no_proses_jl', 'kode_barang', 'kode_status_jual']
pk_concat_pg = "concat(" + ", '|', ".join([f"COALESCE({k}::text, '')" for k in pks]) + ")"
pk_concat_ch = "concat(" + ", '|', ".join([f"toString({k})" for k in pks]) + ")"

cmd = 'PGPASSWORD="postgre!PowerData@202608" psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync --csv -c "SELECT query FROM sch_sync.data_warehouse_pipelines WHERE target_table=\'trd_penjualan\';"'
out = subprocess.check_output(cmd, shell=True).decode('utf-8').strip().split('\n')
cond = ""
for line in out:
    if 'WHERE' in line:
        cond = line[line.rfind('WHERE')+5:].strip().replace('"', '')
cond = re.sub(r'\b[a-z]\.', '', cond)
where_sql = f"WHERE {cond}"

pg_sql = f"SELECT {pk_concat_pg} FROM {schema}.{tbl} {where_sql}"
cmd_pg = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(pg_sql)}"
pg_out = subprocess.check_output(cmd_pg, shell=True).decode('utf-8').strip()
pg_keys = set([k for k in pg_out.split('\n') if k])

ch_sql = f"SELECT {pk_concat_ch} FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'"
ch_out = run_ch_query(ch_sql)
ch_keys = set([k for k in ch_out.split('\n') if k])

missing = pg_keys - ch_keys
print("Missing:", missing)

if missing:
    cols_raw = run_ch_query(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TSV")
    cols = [c for c in cols_raw.split('\n') if c]
    
    missing_list = list(missing)
    for i in range(0, len(missing_list), 100):
        chunk = missing_list[i:i+100]
        
        # First DELETE any ghost records in CH for this chunk!
        for k in chunk:
            parts = k.split('|')
            conds = []
            for j in range(len(pks)):
                v = parts[j].replace('\\', '\\\\').replace("'", "\\'")
                conds.append(f"{pks[j]}='{v}'")
            del_sql = f"ALTER TABLE dw_erp.{tbl} DELETE WHERE kode_perusahaan='{pt}' AND {' AND '.join(conds)}"
            print("Deleting ghost record:", del_sql)
            run_ch_query(del_sql)
        
        # Sleep for a bit to ensure mutation triggers before insert? No, mutation is async but insert overrides.
        time.sleep(1)
        
        where_conds = []
        for k in chunk:
            parts = k.split('|')
            conds = []
            for j in range(len(pks)):
                v = parts[j].replace('\\', '\\\\').replace("'", "''")
                conds.append(f"{pks[j]}='{v}'")
            where_conds.append(f"({' AND '.join(conds)})")
        
        fetch_sql = f"SELECT {', '.join(cols)} FROM {schema}.{tbl} WHERE (" + " OR ".join(where_conds) + ")"
        fetch_cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} --csv -c {shlex.quote(fetch_sql)}"
        out_csv = subprocess.check_output(fetch_cmd, shell=True).decode('utf-8').strip()
        if out_csv:
            f_csv = StringIO(out_csv)
            reader_csv = csv.reader(f_csv)
            header = next(reader_csv, None)
            insert_data = []
            for vals in reader_csv:
                row = [f"'{pt}'"]
                for v in vals:
                    if v == '': row.append('NULL')
                    else: row.append(f"'{v.replace(chr(92), chr(92)+chr(92)).replace(chr(39), chr(92)+chr(39))}'")
                row.append('1')
                row.append('0')
                insert_data.append("(" + ", ".join(row) + ")")
            
            if insert_data:
                ch_cols_str = "`kode_perusahaan`, " + ", ".join([f"`{c}`" for c in cols]) + ", `version`, `is_deleted`"
                insert_sql = f"INSERT INTO dw_erp.{tbl} ({ch_cols_str}) VALUES " + ", ".join(insert_data)
                print("Executing insert...")
                run_ch_query(insert_sql)
print("Done!")
