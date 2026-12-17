import subprocess
import urllib.request
import urllib.parse
import json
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
        print(f"Error querying CH: {query} -> {e}")
        return ""

def get_target_tables():
    out = run_ch_query("SHOW TABLES FROM dw_erp")
    tables = []
    for line in out.split('\n'):
        if line and not line.startswith('cdc_') and not line.startswith('mv_') and not line.startswith('.inner'):
            tables.append(line)
    return tables

def get_pg_query_info(table_name):
    # Find the MV for P001 to deduce schema and table
    mvs = run_ch_query(f"SHOW TABLES FROM dw_erp LIKE 'mv_{table_name}_cdc_p001_ssi_%'")
    mv_name = None
    for line in mvs.split('\n'):
        if line:
            mv_name = line
            break
    
    if not mv_name:
        return None, None
        
    mv_ddl = run_ch_query(f"SHOW CREATE TABLE dw_erp.{mv_name}")
    # Extract the schema and table from the cdc_... table name
    match = re.search(r'cdc_p001_ssi_erp_(sch_.+)_([a-zA-Z0-9_]+)', mv_name)
    if not match:
        return None, None
    schema_name = match.group(1).replace('_' + table_name, '') # approximate, but the full string is sch_erp_inventory_trd_penjualan
    
    # Actually, it's easier: mv_trd_penjualan_cdc_p001_ssi_erp_sch_erp_inventory_trd_penjualan
    # Let's extract from the FROM clause in the DDL
    from_match = re.search(r'FROM dw_erp\.cdc_p001_ssi_erp_(sch_.+)_([a-zA-Z0-9_]+)', mv_ddl)
    if not from_match:
        from_match = re.search(r'cdc_p001_ssi_erp_(sch_.+)', mv_name)
        if not from_match:
            return None, None
        full_pg = from_match.group(1)
        # We need to split schema and table. We know schemas usually start with 'sch_' and tables with 'trd_' or 'ms_' etc.
        # But wait, PG doesn't strictly need schema for the count if we set search_path, or we can just parse it.
        # Let's try splitting by the first 3 underscores: sch_erp_inventory -> sch_erp_inventory.trd_penjualan
        parts = full_pg.split('_')
        schema = parts[0] + '_' + parts[1] + '_' + parts[2]
        table = '_'.join(parts[3:])
        pg_full_table = f"{schema}.{table}"
    else:
        pg_full_table = f"{from_match.group(1)}.{from_match.group(2)}"
        
    # Extract WHERE clause
    where_match = re.search(r'WHERE\s+\((.*?)\)(?:\s+AND\s+\(c\.[a-zA-Z0-9_]+\s+IS\s+NOT\s+NULL\))*', mv_ddl)
    condition = ""
    if where_match:
        # e.g., toYear(c.input_dt) >= 2023
        cond_raw = where_match.group(1)
        # Convert ClickHouse functions back to Postgres
        if 'toYear' in cond_raw:
            col = re.search(r'toYear\(c\.([a-zA-Z0-9_]+)\)', cond_raw).group(1)
            condition = f"EXTRACT(YEAR FROM {col}) >= 2023"
        else:
            condition = cond_raw.replace('c.', '')
            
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
        return int(out)
    except Exception as e:
        return -1

def get_ch_count(pt, target_table):
    out = run_ch_query(f"SELECT count() FROM dw_erp.{target_table} FINAL WHERE is_deleted=0 AND kode_perusahaan='{pt}'")
    try:
        return int(out)
    except:
        return -1

def main():
    print("Fetching target tables...")
    tables = get_target_tables()
    print(f"Found {len(tables)} tables.")
    
    pts = ['P001', 'P003', 'P011']
    
    print(f"{'TABLE':<35} | {'PT':<5} | {'PG COUNT':<10} | {'CH COUNT':<10} | {'DIFF':<10}")
    print("-" * 75)
    
    mismatches = []
    
    for t in tables:
        # Ignore views starting with v_
        if t.startswith('v_') or t.startswith('view_'):
            continue
            
        pg_table, cond = get_pg_query_info(t)
        if not pg_table:
            continue
            
        # We know some tables don't have year filters, but they might have been synced without it.
        # Let's just run the counts.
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
