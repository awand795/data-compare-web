import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -x -c "
SELECT id, name, updated_at FROM sch_sync.templates ORDER BY updated_at DESC LIMIT 5;
" """
out, _ = run_ssh(cmd)
print("Recent templates:\n", out)
