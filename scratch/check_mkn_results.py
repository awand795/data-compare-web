import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c "
SELECT id, run_time, match_count, different_count, error_message FROM sch_sync.schedule_results
WHERE schedule_id = '29d4a1ba-9591-4cd1-a1b7-30ce3ad56178'
ORDER BY run_time DESC LIMIT 3;
" """
out, _ = run_ssh(cmd)
print(out)
