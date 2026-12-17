import subprocess
import urllib.request
import shlex
import csv
from io import StringIO
import re

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    with urllib.request.urlopen(req) as response: return response.read().decode('utf-8').strip()

# Target MKN branch
pt = 'P003'
host = 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com'
pwd = 'MknJakarta'
db = 'mkndarkoerp'

tables = ['trd_pelunasan_piutang', 'trd_pelunasan_piutang_faktur']

# get conditions
cmd = 'PGPASSWORD="postgre!PowerData@202608" psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync --csv -c "SELECT target_table, query FROM sch_sync.data_warehouse_pipelines;"'
out = subprocess.check_output(cmd, shell=True).decode('utf-8')
f = StringIO(out)
reader = csv.reader(f)
conditions = {}
for row in reader:
    if len(row) >= 2 and row[0] in tables:
        q = row[1]
        if 'WHERE' in q:
            cond = q[q.rfind('WHERE')+5:].strip().replace('"', '')
            cond = re.sub(r'\b[a-z]\.', '', cond)
            conditions[row[0]] = cond

# Schemas
schemas = ['sch_erp_inventory', 'sch_erp_ar']

for tbl in tables:
    schema = ""
    for s in schemas:
        q = f"SELECT count(*) FROM information_schema.tables WHERE table_schema='{s}' AND table_name='{tbl}'"
        cmd_pg = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(q)}"
        if subprocess.check_output(cmd_pg, shell=True).decode('utf-8').strip() == '1':
            schema = s
            break
            
    pk_raw = run_ch_query(f"SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='{tbl}' FORMAT TSV")
    pks = [k.strip() for k in pk_raw.split(',')]
    pks = [k for k in pks if k != 'kode_perusahaan']
    
    pk_concat_pg = "concat(" + ", '|', ".join([f"COALESCE({k}::text, '')" for k in pks]) + ")"
    pk_concat_ch = "concat(" + ", '|', ".join([f"toString({k})" for k in pks]) + ")"
    
    where_sql = f"WHERE {conditions[tbl]}" if tbl in conditions else ""
    
    print(f"\nProcessing {tbl} ({schema})")
    print(f"Condition: {where_sql}")
    
    pg_sql = f"SELECT {pk_concat_pg} FROM {schema}.{tbl} {where_sql}"
    cmd_pg = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(pg_sql)}"
    pg_out = subprocess.check_output(cmd_pg, shell=True).decode('utf-8').strip()
    pg_keys = set([k for k in pg_out.split('\n') if k])
    print(f"PG count: {len(pg_keys)}")
    
    ch_sql = f"SELECT {pk_concat_ch} FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'"
    ch_out = run_ch_query(ch_sql)
    ch_keys = set([k for k in ch_out.split('\n') if k])
    print(f"CH count: {len(ch_keys)}")
    
    extra = ch_keys - pg_keys
    missing = pg_keys - ch_keys
    
    print(f"Extra in CH: {len(extra)}")
    print(f"Missing in CH: {len(missing)}")
    
    for k in extra:
        parts = k.split('|')
        conds = []
        for j in range(len(pks)):
            v = parts[j].replace('\\', '\\\\').replace("'", "\\'")
            conds.append(f"{pks[j]}='{v}'")
        del_sql = f"ALTER TABLE dw_erp.{tbl} DELETE WHERE kode_perusahaan='{pt}' AND {' AND '.join(conds)}"
        run_ch_query(del_sql)
        
    if missing:
        cols_raw = run_ch_query(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TSV")
        cols = [c for c in cols_raw.split('\n') if c]
        
        missing_list = list(missing)
        for i in range(0, len(missing_list), 100):
            chunk = missing_list[i:i+100]
            where_conds = []
            for k in chunk:
                parts = k.split('|')
                conds = []
                for j in range(len(pks)):
                    v = parts[j].replace('\\', '\\\\').replace("'", "''") # PG uses '' for escaping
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
                    run_ch_query(insert_sql)
