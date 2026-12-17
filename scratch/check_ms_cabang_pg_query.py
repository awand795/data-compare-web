import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'C:/Users/awand/Downloads/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout.strip(), res.stderr.strip()

out, _ = run_ssh("""PGPASSWORD='local_password' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c "SELECT original_query FROM pipeline_metadata WHERE target_table = 'ms_cabang_pg' LIMIT 1" 2>/dev/null || PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c "SELECT original_query FROM pipeline_metadata WHERE target_table = 'ms_cabang_pg' LIMIT 1" 2>/dev/null""")
print("=== ORIGINAL QUERY FOR ms_cabang_pg ===")
print(out)
