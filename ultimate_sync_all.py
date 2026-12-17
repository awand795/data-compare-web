import subprocess
import urllib.request
import urllib.parse
import shlex
import csv
from io import StringIO
import json
import traceback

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
        return ""

branches = [
    ('P001', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'ssidarkoerp'),
    ('P003', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta', 'mkndarkoerp'),
    ('P011', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'bpidarkoerp')
]

schemas = ['sch_erp_inventory', 'sch_erp_sales', 'sch_erp_gudang', 'sch_erp_ar', 'sch_erp_finance', 'sch_erp_ap', 'sch_erp_purchasing']

# Get all tr% tables from ClickHouse
tables_raw = run_ch_query("SELECT name FROM system.tables WHERE database='dw_erp' AND name LIKE 'tr%' AND name NOT LIKE 'v_%' AND name NOT LIKE 'mv_%' FORMAT TSV")
tables = [t for t in tables_raw.split('\n') if t]

# Find their schemas in PG (just using P001 as reference)
table_schemas = {}
for tbl in tables:
    for schema in schemas:
        q = f"SELECT count(*) FROM information_schema.tables WHERE table_schema='{schema}' AND table_name='{tbl}'"
        cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(q)}"
        try:
            out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
            if out == '1':
                table_schemas[tbl] = schema
                break
        except:
            pass

print(f"Mapped {len(table_schemas)}/{len(tables)} tables to schemas.")

for tbl in tables:
    if tbl not in table_schemas:
        print(f"Skipping {tbl}, no PG schema found.")
        continue
        
    schema = table_schemas[tbl]
    
    # Get Primary Keys from CH
    pk_raw = run_ch_query(f"SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='{tbl}' FORMAT TSV")
    if not pk_raw:
        continue
    
    pks = [k.strip() for k in pk_raw.split(',')]
    pks = [k for k in pks if k != 'kode_perusahaan']
    
    if not pks:
        continue
        
    pk_concat_pg = "concat(" + ", '|', ".join([f"COALESCE({k}::text, '')" for k in pks]) + ")"
    pk_concat_ch = "concat(" + ", '|', ".join([f"toString({k})" for k in pks]) + ")"
    
    print(f"\n=========================================")
    print(f"Syncing table: {tbl} (PK: {', '.join(pks)})")
    
    for pt, host, pwd, db in branches:
        print(f"  --- {pt} ---")
        
        # PG Keys (Limit to recent to avoid massive memory usage if needed, but doing all is better)
        # We will use WHERE update_dt >= '2023-01-01' or similar if it has it, else all.
        q_cols = f"SELECT column_name FROM information_schema.columns WHERE table_schema='{schema}' AND table_name='{tbl}'"
        cmd_cols = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(q_cols)}"
        cols_out = subprocess.check_output(cmd_cols, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        pg_cols_list = [c for c in cols_out.split('\n') if c]
        
        date_filter = ""
        if "update_dt" in pg_cols_list:
            date_filter = "WHERE update_dt >= '2026-01-01' OR input_dt >= '2026-01-01'"
        
        pg_sql = f"SELECT {pk_concat_pg} FROM {schema}.{tbl} {date_filter}"
        cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(pg_sql)}"
        try:
            pg_out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
            pg_keys = set([k for k in pg_out.split('\n') if k])
        except:
            pg_keys = set()
            print(f"    Failed to fetch PG keys.")
            
        ch_sql = f"SELECT {pk_concat_ch} FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'"
        ch_out = run_ch_query(ch_sql)
        ch_keys = set([k for k in ch_out.split('\n') if k])
        
        missing_in_ch = pg_keys - ch_keys
        extra_in_ch = ch_keys - pg_keys
        
        # Filter extra_in_ch that might just be old records not returned by our date_filter
        if date_filter and extra_in_ch:
            # Re-fetch from PG exactly those extra to see if they truly are deleted
            print(f"    Verifying {len(extra_in_ch)} extras in CH...")
            to_delete = set()
            chunk_size = 500
            extra_list = list(extra_in_ch)
            for i in range(0, len(extra_list), chunk_size):
                chunk = extra_list[i:i+chunk_size]
                where_conds = []
                for k in chunk:
                    parts = k.split('|')
                    if len(parts) == len(pks):
                        cond = " AND ".join([f"{pks[j]}='{parts[j]}'" for j in range(len(pks))])
                        where_conds.append(f"({cond})")
                if where_conds:
                    v_sql = f"SELECT {pk_concat_pg} FROM {schema}.{tbl} WHERE " + " OR ".join(where_conds)
                    v_cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(v_sql)}"
                    try:
                        v_out = subprocess.check_output(v_cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
                        v_found = set([k for k in v_out.split('\n') if k])
                        to_delete.update(set(chunk) - v_found)
                    except:
                        pass
            extra_in_ch = to_delete
            
        print(f"    Missing in CH: {len(missing_in_ch)}, Extra in CH: {len(extra_in_ch)}")
        
        # DELETES
        if extra_in_ch:
            print(f"    Deleting {len(extra_in_ch)} extras...")
            for k in extra_in_ch:
                parts = k.split('|')
                if len(parts) == len(pks):
                    cond = " AND ".join([f"{pks[j]}='{parts[j].replace(chr(39), chr(39)+chr(39))}'" for j in range(len(pks))])
                    del_sql = f"ALTER TABLE dw_erp.{tbl} DELETE WHERE kode_perusahaan='{pt}' AND {cond}"
                    run_ch_query(del_sql)
                    
        # INSERTS
        if missing_in_ch:
            print(f"    Inserting {len(missing_in_ch)} missing...")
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
                    fetch_sql = f"SELECT {', '.join(cols)} FROM {schema}.{tbl} WHERE " + " OR ".join(where_conds)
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
                                    if v == '':
                                        row.append('NULL')
                                    else:
                                        v_esc = v.replace("'", "''")
                                        row.append(f"'{v_esc}'")
                                row.append('1')
                                row.append('0')
                                insert_data.append("(" + ", ".join(row) + ")")
                                
                            if insert_data:
                                ch_cols_str = "`kode_perusahaan`, " + ", ".join([f"`{c}`" for c in cols]) + ", `version`, `is_deleted`"
                                insert_sql = f"INSERT INTO dw_erp.{tbl} ({ch_cols_str}) VALUES " + ", ".join(insert_data)
                                run_ch_query(insert_sql)
                    except Exception as e:
                        print(f"      Error fetching/inserting chunk: {e}")
                        
        print(f"    Done {pt}.")
