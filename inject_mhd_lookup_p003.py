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
    except urllib.error.HTTPError as e:
        print(e.read().decode('utf-8'))
        raise e

def get_pg_keys():
    sql = "SELECT concat(kode_group_lookup, '|', kode_lookup) FROM sch_erp_system.mhd_lookup;"
    cmd = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return set(out.split('\n'))

def get_ch_keys():
    sql = "SELECT concat(kode_group_lookup, '|', kode_lookup) FROM dw_erp.mhd_lookup FINAL WHERE is_deleted=0 AND kode_perusahaan='P003'"
    out = run_ch_query(sql)
    return set(out.split('\n'))

print("Fetching PG keys P003...")
pg = get_pg_keys()
print(f"PG count: {len(pg)}")

print("Fetching CH keys P003...")
ch = get_ch_keys()
print(f"CH count: {len(ch)}")

missing = pg - ch
print(f"Missing in CH: {missing}")

if missing:
    cols_raw = run_ch_query("SELECT name FROM system.columns WHERE database='dw_erp' AND table='mhd_lookup' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TSV")
    cols = [c for c in cols_raw.split('\n') if c]

    keys_sql = []
    for m in missing:
        if m:
            parts = m.split('|')
            kg = parts[0]
            kl = parts[1]
            keys_sql.append(f"(kode_group_lookup='{kg}' AND kode_lookup='{kl}')")
            
    where_clause = " OR ".join(keys_sql)
    sql_full = f"SELECT {', '.join(cols)} FROM sch_erp_system.mhd_lookup WHERE {where_clause};"
    cmd2 = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp --csv -c {shlex.quote(sql_full)}"
    out2 = subprocess.check_output(cmd2, shell=True).decode('utf-8').strip()

    f = StringIO(out2)
    reader = csv.reader(f)
    header = next(reader)

    insert_data = []
    for vals in reader:
        row = ["'P003'"]
        for v in vals:
            if v == '':
                row.append('NULL')
            else:
                v_esc = v.replace("'", "''")
                row.append(f"'{v_esc}'")
        row.append('9999999999999')
        row.append('0')
        insert_data.append("(" + ", ".join(row) + ")")

    if insert_data:
        ch_cols_str = "`kode_perusahaan`, " + ", ".join([f"`{c}`" for c in cols]) + ", `version`, `is_deleted`"
        insert_sql = f"INSERT INTO dw_erp.mhd_lookup ({ch_cols_str}) VALUES " + ", ".join(insert_data)
        run_ch_query(insert_sql)
        print("Injected missing row into mhd_lookup P003.")
    else:
        print("No data found in PG.")
else:
    print("No missing data!")
