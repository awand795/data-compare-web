import subprocess
import json

schedule_map = {
    # SSI (19:00 - 19:06)
    "SSI -> GET DATA MASTER CABANG HR SSI": "0 0 19 * * *",
    "SSI -> GET DATA MASTER CABANG HR MKN": "0 1 19 * * *",
    "SSI -> GET DATA MASTER CABANG HR BPI": "0 2 19 * * *",
    "SSI -> GET DATA MASTER PEGAWAI HR SSI": "0 4 19 * * *",
    "SSI -> GET DATA MASTER PEGAWAI HR MKN": "0 5 19 * * *",
    "SSI -> GET DATA MASTER PEGAWAI HR BPI": "0 6 19 * * *",
    
    # MKN (19:10 - 19:16)
    "MKN -> GET DATA MASTER CABANG HR MKN": "0 11 19 * * *",
    "MKN -> GET DATA MASTER PEGAWAI HR SSI": "0 14 19 * * *",
    "MKN -> GET DATA MASTER PEGAWAI HR MKN": "0 15 19 * * *",
    "MKN -> GET DATA MASTER PEGAWAI HR BPI": "0 16 19 * * *",
    
    # BPI (19:21 - 19:26)
    "BPI -> GET DATA MASTER CABANG HR": "0 22 19 * * *",
    "BPI -> GET DATA MASTER PEGAWAI HR SSI": "0 24 19 * * *",
    "BPI -> GET DATA MASTER PEGAWAI MKN": "0 25 19 * * *",
    "BPI -> GET DATA MASTER PEGAWAI HR BPI": "0 26 19 * * *",
    
    # CCL (19:30 - 19:31)
    "CCL -> GET DATA MASTER CABANG HR": "0 30 19 * * *",
    "CCL -> GET DATA MASTER PEGAWAI HR": "0 31 19 * * *",
    
    # CJA (19:35 - 19:36)
    "CJA -> GET DATA MASTER CABANG HR": "0 35 19 * * *",
    "CJA -> GET DATA MASTER PEGAWAI HR": "0 36 19 * * *",
    
    # CMU (19:40 - 19:41)
    "CMU -> GET DATA MASTER CABANG HR": "0 40 19 * * *",
    "CMU -> GET DATA MASTER PEGAWAI HR": "0 41 19 * * *",
    
    # LPM (19:45 - 19:48)
    "LPM -> GET DATA MASTER CABANG HR LPM": "0 45 19 * * *",
    "LPM -> GET DATA MASTER CABANG HR TWM": "0 46 19 * * *",
    "LPM -> GET DATA MASTER PEGAWAI HR LPM": "0 47 19 * * *",
    "LPM -> GET DATA MASTER PEGAWAI HR TWM": "0 48 19 * * *",
    
    # LPM BENGKEL (19:50 - 19:51)
    "LPM BENGKEL -> GET DATA MASTER CABANG HR": "0 50 19 * * *",
    "LPM BENGKEL -> GET DATA MASTER PEGAWAI HR": "0 51 19 * * *",
    
    # MAM (19:55 - 19:56)
    "MAM -> GET DATA MASTER CABANG HR": "0 55 19 * * *",
    "MAM -> GET DATA MASTER PEGAWAI HR": "0 56 19 * * *",
    
    # MBI (20:00 - 20:01)
    "MBI -> GET DATA MASTER CABANG HR": "0 0 20 * * *",
    "MBI -> GET DATA MASTER PEGAWAI  HR": "0 1 20 * * *",
    
    # MPI (20:05 - 20:06)
    "MPI -> GET DATA MASTER CABANG HR": "0 5 20 * * *",
    "MPI -> GET DATA MASTER PEGAWAI HR": "0 6 20 * * *",
    
    # MPS (20:10 - 20:11)
    "MPS -> GET DATA MASTER CABANG HR": "0 10 20 * * *",
    "MPS -> GET DATA MASTER PEGAWAI HR": "0 11 20 * * *",
    
    # TWM (20:15 - 20:17)
    "TWM -> GET DATA MASTER CABANG HR TWM": "0 15 20 * * *",
    "TWM -> GET DATA MASTER PEGAWAI TWM": "0 16 20 * * *",
    "TWM -> GET DATA MASTER PEGAWAI LPM": "0 17 20 * * *",
}

# Fetch items from remote
cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "curl -s http://localhost:8081/api/api-schedulers"
]

res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
data = json.loads(res.stdout)

target = [x for x in data if x.get("groupName") in ["GET-DATA-MASTER-CABANG-HR", "GET-DATA-MASTER-PEGAWAI-HR"]]

updates_to_run = []
for t in target:
    new_cron = schedule_map.get(t["name"])
    if new_cron:
        t["cronExpression"] = new_cron
        updates_to_run.append(t)

print(f"Preparing to apply {len(updates_to_run)} updates to remote server...")

json_payload = json.dumps(updates_to_run)

# Apply updates directly on remote server via a single python snippet
remote_python = f'''
import urllib.request, json

items = json.loads({repr(json_payload)})
base_url = "http://localhost:8081/api/api-schedulers"


success = 0
failed = 0
for it in items:
    url = f"{{base_url}}/{{it['id']}}"
    req = urllib.request.Request(
        url,
        data=json.dumps(it).encode("utf-8"),
        headers={{"Content-Type": "application/json"}},
        method="PUT"
    )
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            print(f"[SUCCESS] {{it['name']}} -> {{data.get('cronExpression')}}")
            success += 1
    except Exception as e:
        print(f"[FAILED] {{it['name']}} -> {{e}}")
        failed += 1

print(f"\\nDONE: {{success}} success, {{failed}} failed.")
'''

p = subprocess.Popen(
    ["ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem", "-p", "8822", "-o", "StrictHostKeyChecking=no", "awanda@94.237.69.119", "python3"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8'
)
out, err = p.communicate(input=remote_python)
print(out)
if err:
    print("Stderr:", err)
