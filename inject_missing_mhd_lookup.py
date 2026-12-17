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

cols_raw = run_ch_query("SELECT name FROM system.columns WHERE database='dw_erp' AND table='mhd_lookup' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TSV")
cols = [c for c in cols_raw.split('\n') if c]

sql = f"SELECT {', '.join(cols)} FROM sch_erp_system.mhd_lookup WHERE kode_group_lookup='CETAK-DOKUMEN' AND kode_lookup='FORMAT-SPB-GDKOM'"
cmd = f"PGPASSWORD='SsiJakarta' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp --csv -c {shlex.quote(sql)}"
out = subprocess.check_output(cmd, shell=True).decode('utf-8').strip()

f = StringIO(out)
reader = csv.reader(f)
header = next(reader)

insert_data = []
for vals in reader:
    row = ["'P001'"]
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
    print("Injected 1 missing row into mhd_lookup P001.")
else:
    print("No data found in PG.")
