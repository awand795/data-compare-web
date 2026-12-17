import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -x -c "
SELECT deploy_id, target_table, source_connection_id, source_connection_ids 
FROM sch_sync.data_warehouse_pipelines 
WHERE target_table = 'ms_pegawai_hr';
" """
out, _ = run_ssh(cmd)
print(out)
