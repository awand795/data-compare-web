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

cols_raw = run_ch_query("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trd_penjualan' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TSV")
cols = [c for c in cols_raw.split('\n') if c]

sql = f"SELECT {', '.join(cols)} FROM sch_erp_inventory.trd_penjualan WHERE no_ord_jl='SO00326011727' AND kode_barang IN ('RKH-131P1-KVYXB-1100', 'RKH-131P3-KVYXB-1100')"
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

ch_cols_str = "`kode_perusahaan`, " + ", ".join([f"`{c}`" for c in cols]) + ", `version`, `is_deleted`"
insert_sql = f"INSERT INTO dw_erp.trd_penjualan ({ch_cols_str}) VALUES " + ", ".join(insert_data)

run_ch_query(insert_sql)
print("Injected 2 missing rows into trd_penjualan P001.")
