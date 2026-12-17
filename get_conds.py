import subprocess
cmd = 'PGPASSWORD="postgre!PowerData@202608" psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync --csv -c "SELECT target_table, query FROM sch_sync.data_warehouse_pipelines;"'
out = subprocess.check_output(cmd, shell=True).decode('utf-8')
lines = out.split('\n')
for line in lines:
    if 'WHERE' in line or 'where' in line:
        print(line[:200]) # just print a preview of the condition
