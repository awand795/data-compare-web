import subprocess
import urllib.request
import urllib.parse
import shlex
import csv
from io import StringIO
import re

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    try:
        with urllib.request.urlopen(req) as response: return response.read().decode('utf-8').strip()
    except Exception as e: return ""

# Get Pipeline conditions
cmd = 'PGPASSWORD="postgre!PowerData@202608" psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync --csv -c "SELECT target_table, query FROM sch_sync.data_warehouse_pipelines;"'
out = subprocess.check_output(cmd, shell=True).decode('utf-8')
f = StringIO(out)
reader = csv.reader(f)
conditions = {}
for row in reader:
    if len(row) >= 2:
        tbl = row[0]
        q = row[1]
        # Extract WHERE condition if any
        if 'WHERE' in q:
            cond = q[q.find('WHERE') + 5:].strip()
            # sometimes there is an alias like 'a.tgl_tran'. We should strip the alias if possible or just use it.
            # But the alias might not work if we just query the table directly.
            # Let's just do a naive replace of 'a.', 'b.', 'c.', 'x.', 'y.', 'h.', 'd.' with ''
            cond = re.sub(r'\b[a-z]\.', '', cond)
            conditions[tbl] = cond

branches = [
    ('P001', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'ssidarkoerp'),
    ('P003', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta', 'mkndarkoerp'),
    ('P011', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'bpidarkoerp')
]

schemas = ['sch_erp_inventory', 'sch_erp_sales', 'sch_erp_gudang', 'sch_erp_ar', 'sch_erp_finance', 'sch_erp_ap', 'sch_erp_purchasing']

tables_raw = run_ch_query("SELECT name FROM system.tables WHERE database='dw_erp' AND name LIKE 'tr%' AND name NOT LIKE 'v_%' AND name NOT LIKE 'mv_%' FORMAT TSV")
tables = [t for t in tables_raw.split('\n') if t]

table_schemas = {}
for tbl in tables:
    for schema in schemas:
        q = f"SELECT count(*) FROM information_schema.tables WHERE table_schema='{schema}' AND table_name='{tbl}'"
        cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(q)}"
        try:
            out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
            if out == '1': table_schemas[tbl] = schema; break
        except: pass

for tbl in tables:
    if tbl not in table_schemas: continue
    schema = table_schemas[tbl]
    
    pk_raw = run_ch_query(f"SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='{tbl}' FORMAT TSV")
    if not pk_raw: continue
    
    pks = [k.strip() for k in pk_raw.split(',')]
    pks = [k for k in pks if k != 'kode_perusahaan']
    if not pks: continue
        
    pk_concat_pg = "concat(" + ", '|', ".join([f"COALESCE({k}::text, '')" for k in pks]) + ")"
    pk_concat_ch = "concat(" + ", '|', ".join([f"toString({k})" for k in pks]) + ")"
    
    print(f"\n=========================================")
    print(f"Restoring table: {tbl} (PK: {', '.join(pks)})")
    
    pg_where = ""
    if tbl in conditions:
        pg_where = f"WHERE {conditions[tbl]}"
        print(f"  Applying condition: {pg_where}")
    else:
        print(f"  No specific pipeline condition.")
    
    for pt, host, pwd, db in branches:
        print(f"  --- {pt} ---")
        pg_sql = f"SELECT {pk_concat_pg} FROM {schema}.{tbl} {pg_where}"
        cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(pg_sql)}"
        try:
            pg_out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
            pg_keys = set([k for k in pg_out.split('\n') if k])
        except Exception as e: 
            print(f"    Failed to fetch PG keys: {e}")
            pg_keys = set()
            
        ch_sql = f"SELECT {pk_concat_ch} FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'"
        ch_out = run_ch_query(ch_sql)
        ch_keys = set([k for k in ch_out.split('\n') if k])
        
        missing_in_ch = pg_keys - ch_keys
        print(f"    Missing in CH: {len(missing_in_ch)} (WILL RESTORE)")
        
        if missing_in_ch:
            cols_raw = run_ch_query(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TSV")
            cols = [c for c in cols_raw.split('\n') if c]
            
            chunk_size = 100
            missing_list = list(missing_in_ch)
            for i in range(0, len(missing_list), chunk_size):
                chunk = missing_list[i:i+chunk_size]
                where_conds = []
                for k in chunk:
                    parts = k.split('|')
                    if len(parts) == len(pks):
                        cond = " AND ".join([f"{pks[j]}='{parts[j].replace(chr(39), chr(39)+chr(39))}'" for j in range(len(pks))])
                        where_conds.append(f"({cond})")
                
                if where_conds:
                    fetch_sql = f"SELECT {', '.join(cols)} FROM {schema}.{tbl} WHERE (" + " OR ".join(where_conds) + ")"
                    fetch_cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} --csv -c {shlex.quote(fetch_sql)}"
                    try:
                        out = subprocess.check_output(fetch_cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
                        if out:
                            f = StringIO(out)
                            reader = csv.reader(f)
                            header = next(reader, None)
                            insert_data = []
                            for vals in reader:
                                row = [f"'{pt}'"]
                                for v in vals:
                                    if v == '': row.append('NULL')
                                    else: row.append(f"'{v.replace(chr(39), chr(39)+chr(39))}'")
                                row.append('1')
                                row.append('0')
                                insert_data.append("(" + ", ".join(row) + ")")
                                
                            if insert_data:
                                ch_cols_str = "`kode_perusahaan`, " + ", ".join([f"`{c}`" for c in cols]) + ", `version`, `is_deleted`"
                                insert_sql = f"INSERT INTO dw_erp.{tbl} ({ch_cols_str}) VALUES " + ", ".join(insert_data)
                                run_ch_query(insert_sql)
                    except Exception as e: print(f"      Error: {e}")
        print(f"    Done {pt}.")
