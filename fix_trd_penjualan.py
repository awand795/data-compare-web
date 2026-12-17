import subprocess
import urllib.request
import urllib.parse
import shlex

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    with urllib.request.urlopen(req) as response: return response.read().decode('utf-8').strip()

# Keys for trd_penjualan
# Let's get primary key from CH:
pk_raw = run_ch_query("SELECT primary_key FROM system.tables WHERE database='dw_erp' AND name='trd_penjualan' FORMAT TSV")
pks = [k.strip() for k in pk_raw.split(',')]
pks = [k for k in pks if k != 'kode_perusahaan']
print("PKs:", pks)

pk_concat_pg = "concat(" + ", '|', ".join([f"COALESCE({k}::text, '')" for k in pks]) + ")"
pk_concat_ch = "concat(" + ", '|', ".join([f"toString({k})" for k in pks]) + ")"

# get condition for trd_penjualan
cmd = 'PGPASSWORD="postgre!PowerData@202608" psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync --csv -c "SELECT query FROM sch_sync.data_warehouse_pipelines WHERE target_table=\'trd_penjualan\';"'
out = subprocess.check_output(cmd, shell=True).decode('utf-8').strip().split('\n')
cond = ""
for line in out:
    if 'WHERE' in line:
        cond = line[line.rfind('WHERE')+5:].strip().replace('"', '')
import re
cond = re.sub(r'\b[a-z]\.', '', cond)
print("Cond:", cond)

where_sql = f"WHERE {cond}" if cond else ""

pg_sql = f"SELECT {pk_concat_pg} FROM sch_erp_inventory.trd_penjualan {where_sql}"
cmd_pg = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -t -A -c {shlex.quote(pg_sql)}"
pg_out = subprocess.check_output(cmd_pg, shell=True).decode('utf-8').strip()
pg_keys = set([k for k in pg_out.split('\n') if k])
print("PG count:", len(pg_keys))

ch_sql = f"SELECT {pk_concat_ch} FROM dw_erp.trd_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'"
ch_out = run_ch_query(ch_sql)
ch_keys = set([k for k in ch_out.split('\n') if k])
print("CH count:", len(ch_keys))

extra = ch_keys - pg_keys
print("Extra in CH:", extra)

for k in extra:
    parts = k.split('|')
    conds = []
    for j in range(len(pks)):
        conds.append(f"{pks[j]}='{parts[j].replace(chr(39), chr(39)+chr(39))}'")
    del_sql = f"ALTER TABLE dw_erp.trd_penjualan DELETE WHERE kode_perusahaan='P001' AND {' AND '.join(conds)}"
    print("Executing:", del_sql)
    run_ch_query(del_sql)
print("Done!")
