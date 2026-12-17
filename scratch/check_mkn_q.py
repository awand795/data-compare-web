import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "
SELECT mappings FROM sch_sync.schedules WHERE id = '29d4a1ba-9591-4cd1-a1b7-30ce3ad56178';
" """
out, _ = run_ssh(cmd)
m = json.loads(out)
for row in m:
    lines_src = row.get("customQuerySource", "").split("\n")
    for i, l in enumerate(lines_src):
        if "MS-PEGAWAI-HR" in l:
            print("SRC line:", l)
            if i > 0: print("  prev:", lines_src[i-1])
            if i < len(lines_src)-1: print("  next:", lines_src[i+1])
