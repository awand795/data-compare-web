import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== DETAILS FOR RESULT 484d427b-bd2e-4a6f-b031-378243cc517b ===")
sql = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "
SELECT details FROM sch_sync.schedule_results WHERE id = '484d427b-bd2e-4a6f-b031-378243cc517b';
" """
out, _ = run_ssh(sql)
print(out)
