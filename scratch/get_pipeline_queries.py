import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== PIPELINE QUERY FOR ms_langganan ===")
cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "SELECT query FROM sch_sync.data_warehouse_pipelines WHERE target_table = 'ms_langganan' LIMIT 1;" """
q_langganan, _ = run_ssh(cmd)
print(q_langganan)

print("\n=== PIPELINE QUERY FOR ms_pegawai_hr ===")
cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "SELECT query FROM sch_sync.data_warehouse_pipelines WHERE target_table = 'ms_pegawai_hr' LIMIT 1;" """
q_pegawai_hr, _ = run_ssh(cmd)
print(q_pegawai_hr)
