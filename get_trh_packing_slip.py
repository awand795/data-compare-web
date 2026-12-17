import subprocess
import csv
from io import StringIO

cmd = 'PGPASSWORD="postgre!PowerData@202608" psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync --csv -c "SELECT target_table, query FROM sch_sync.data_warehouse_pipelines;"'
out = subprocess.check_output(cmd, shell=True).decode('utf-8')
f = StringIO(out)
reader = csv.reader(f)
for row in reader:
    if row and row[0] == 'trh_packing_slip':
        print("QUERY FOR trh_packing_slip:")
        print(row[1])
        break
