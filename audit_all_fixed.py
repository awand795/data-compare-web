import subprocess
import urllib.request
import urllib.parse
import re
import shlex

CH_CREDS = 'default:click!EnergyData@202608'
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
        return ""

def get_target_tables():
    out = run_ch_query("SHOW TABLES FROM dw_erp")
    tables = []
    for line in out.split('\n'):
        if line and not line.startswith('cdc_') and not line.startswith('mv_') and not line.startswith('.inner') and not line.startswith('v_') and not line.startswith('view_'):
            tables.append(line)
    return tables

def get_pg_query_info(table_name):
    mvs = run_ch_query(f"SHOW TABLES FROM dw_erp LIKE 'mv_{table_name}_cdc_p001_ssi_%'")
    mv_name = None
    for line in mvs.split('\n'):
        if line:
            mv_name = line
            break
    
    if not mv_name:
        return None, None
        
    mv_ddl = run_ch_query(f"SHOW CREATE TABLE dw_erp.{mv_name}")
    if not mv_ddl:
        return None, None
        
    from_match = re.search(r'cdc_p001_ssi_erp_(sch_.+)', mv_name)
    if not from_match:
        return None, None
    full_pg = from_match.group(1)
    parts = full_pg.split('_')
    schema = parts[0] + '_' + parts[1] + '_' + parts[2]
    table = '_'.join(parts[3:])
    pg_full_table = f"{schema}.{table}"
        
    # Extract the VERY LAST WHERE clause in the DDL
    where_parts = mv_ddl.split('WHERE ')
    if len(where_parts) > 1:
        last_where = where_parts[-1].strip()
        # The last_where might contain some stuff, but it's usually just the conditions
        cond_raw = last_where
        
        # We only care about the year filter because the IS NOT NULL filters are just for MVs
        year_match = re.search(r'toYear\([a-z]\.([a-zA-Z0-9_]+)\)\s*>=\s*([0-9]{4})', cond_raw)
        if year_match:
            condition = f"EXTRACT(YEAR FROM {year_match.group(1)}) >= {year_match.group(2)}"
        else:
            # Maybe it's CAST(a.periode_tahun AS int) >= 2023
            cast_match = re.search(r'CAST\([a-z]\.([a-zA-Z0-9_]+),\s*\'int\'\)\s*>=\s*([0-9]{4})', cond_raw)
            if cast_match:
                condition = f"CAST({cast_match.group(1)} AS integer) >= {cast_match.group(2)}"
            else:
                condition = ""
    else:
        condition = ""
            
    return pg_full_table, condition

def get_pg_count(pt, pg_table, condition):
    if pt == 'P001':
        db, host, pwd = 'ssidarkoerp', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta'
    elif pt == 'P003':
        db, host, pwd = 'mkndarkoerp', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta'
    elif pt == 'P011':
        db, host, pwd = 'bpidarkoerp', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta'
        
    where_clause = f"WHERE {condition}" if condition else ""
    sql = f"SELECT count(*) FROM {pg_table} {where_clause};"
    
    cmd = f"PGPASSWORD={pwd} psql -h {host} -p 8832 -U dbadmin -d {db} -t -A -c {shlex.quote(sql)}"
    try:
        out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
        return int(out) if out.isdigit() else -1
    except Exception as e:
        return -1

def get_ch_count(pt, target_table):
    out = run_ch_query(f"SELECT count() FROM dw_erp.{target_table} FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'")
    try:
        return int(out)
    except:
        return -1

def main():
    tables = get_target_tables()
    pts = ['P001', 'P003', 'P011']
    
    print(f"{'TABLE':<35} | {'PT':<5} | {'PG COUNT':<10} | {'CH COUNT':<10} | {'DIFF':<10}")
    print("-" * 75)
    
    mismatches = []
    
    for t in tables:
        pg_table, cond = get_pg_query_info(t)
        if not pg_table:
            continue
            
        for pt in pts:
            ch_c = get_ch_count(pt, t)
            pg_c = get_pg_count(pt, pg_table, cond)
            
            diff = ch_c - pg_c
            print(f"{t:<35} | {pt:<5} | {pg_c:<10} | {ch_c:<10} | {diff:<10}")
            
            if diff != 0:
                mismatches.append((t, pt, pg_table, cond, pg_c, ch_c))

    print("\n\n--- MISMATCH SUMMARY ---")
    for m in mismatches:
        print(f"Table: {m[0]}, PT: {m[1]}, PG: {m[4]}, CH: {m[5]}, Diff: {m[5] - m[4]}")
        print(f"   PG Query: SELECT * FROM {m[2]} WHERE {m[3]}")

if __name__ == '__main__':
    main()
