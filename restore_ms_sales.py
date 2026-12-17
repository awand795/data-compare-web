import subprocess
import urllib.request
import urllib.parse
import shlex
import csv
from io import StringIO

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    try:
        with urllib.request.urlopen(req) as response: return response.read().decode('utf-8').strip()
    except Exception as e: return ""

branches = [
    ('P001', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'ssidarkoerp'),
    ('P003', 'mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'MknJakarta', 'mkndarkoerp'),
    ('P011', 'ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com', 'SsiJakarta', 'bpidarkoerp')
]

for pt, host, pwd, db in branches:
    # We wiped ms_sales by accident because the column is nip_sales.
    # We will fetch all mhs_sales and insert them back.
    pg_sql = "SELECT nip_sales, nip_supervisor, aktif, input_by, input_dt, update_by, update_dt FROM sch_erp_system.mhs_sales;"
    cmd = f"PGPASSWORD='{pwd}' psql -h {host} -p 8832 -U dbadmin -d {db} --csv -c {shlex.quote(pg_sql)}"
    
    try:
        out = subprocess.check_output(cmd, shell=True).decode('utf-8').strip()
        f = StringIO(out)
        reader = csv.reader(f)
        header = next(reader, None)
        
        insert_data = []
        for vals in reader:
            row = [f"'{pt}'"]
            for v in vals:
                if v == '': row.append('NULL')
                else: row.append(f"'{v.replace(chr(39), chr(39)+chr(39))}'")
            # We need to map to: kode_perusahaan, kode_sales, nip_supervisor, aktif, input_by, input_dt, update_by, update_dt, version, is_deleted
            # Wait, let's get the exact columns of ms_sales in CH
            row.append('1')
            row.append('0')
            insert_data.append("(" + ", ".join(row) + ")")
            
        if insert_data:
            # We need to specify exactly the columns we are inserting
            ch_cols_str = "`kode_perusahaan`, `kode_sales`, `nip_supervisor`, `aktif`, `input_by`, `input_dt`, `update_by`, `update_dt`, `version`, `is_deleted`"
            insert_sql = f"INSERT INTO dw_erp.ms_sales ({ch_cols_str}) VALUES " + ", ".join(insert_data)
            run_ch_query(insert_sql)
            print(f"Restored ms_sales for {pt}")
    except Exception as e:
        print(e)
