import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== 1. Pipelines for langganan and pegawai ===")
sql_pipe = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "
SELECT deploy_id, target_table, source_connection_id, target_database FROM sch_sync.data_warehouse_pipelines WHERE target_table ILIKE '%langganan%' OR target_table ILIKE '%pegawai%';
" """
out, err = run_ssh(sql_pipe)
print("Pipelines:\n", out)
if err:
    print("Err:", err)

print("=== 2. Check schedules related to SSI or langganan / pegawai ===")
sql_sched = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "
SELECT id, name, source_connection_id, target_connection_id FROM sch_sync.schedules WHERE name ILIKE '%ssi%' OR name ILIKE '%langganan%' OR name ILIKE '%pegawai%';
" """
out, err = run_ssh(sql_sched)
print("Schedules:\n", out)
