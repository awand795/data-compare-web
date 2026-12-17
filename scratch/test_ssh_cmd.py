import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -x -c "SELECT id, name, custom_query_source, custom_query_target, mappings FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b';" """
out, err = run_ssh(cmd)
print("OUT:\n", out)
if err: print("ERR:\n", err)
