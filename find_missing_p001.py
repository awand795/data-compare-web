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

def get_pg_keys():
    sql = """
    SELECT concat(no_ord_jl, '_', kode_barang, '_', COALESCE(urutan_input::text, '0')) 
    FROM sch_erp_inventory.trd_penjualan 
    WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 
      AND no_ord_jl IS NOT NULL 
      AND no_proses_jl IS NOT NULL 
      AND kode_barang IS NOT NULL 
      AND kode_status_jual IS NOT NULL;
    """
    cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return set(out.split('\n'))

def get_ch_keys():
    sql = "SELECT concat(no_ord_jl, '_', kode_barang, '_', COALESCE(toString(urutan_input), '0')) FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'"
    out = run_ch_query(sql)
    return set(out.split('\n'))

print("Fetching PG keys P001...")
pg_keys = get_pg_keys()
print(f"PG count: {len(pg_keys)}")

print("Fetching CH keys P001...")
ch_keys = get_ch_keys()
print(f"CH count: {len(ch_keys)}")

missing = pg_keys - ch_keys
print(f"Missing in CH (P001): {missing}")

# If we find them, let's fetch the full records from PG and write an INSERT statement.
if missing:
    keys_sql = []
    for m in missing:
        if m:
            parts = m.split('_')
            no_ord = parts[0]
            kb = parts[1]
            ur = parts[2]
            if ur == '0':
                keys_sql.append(f"(no_ord_jl='{no_ord}' AND kode_barang='{kb}')")
            else:
                keys_sql.append(f"(no_ord_jl='{no_ord}' AND kode_barang='{kb}' AND urutan_input={ur})")
    
    where_clause = " OR ".join(keys_sql)
    sql_full = f"SELECT * FROM sch_erp_inventory.trd_penjualan WHERE {where_clause};"
    cmd2 = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(sql_full)}"
    out2 = subprocess.check_output(cmd2, shell=True).decode('utf-8').strip()
    print("PG full records:")
    print(out2)
