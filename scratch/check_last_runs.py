import subprocess
import json

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no", "-n",
    "awanda@94.237.69.119",
    "curl -s http://localhost:8081/api/api-schedulers"
]

res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
data = json.loads(res.stdout)

target = [x for x in data if x.get("groupName") in ["GET-DATA-MASTER-CABANG-HR", "GET-DATA-MASTER-PEGAWAI-HR"]]
for x in target:
    print(f"{x['name']:<45} | Status: {x.get('lastRunStatus')} | LastRun: {x.get('lastRunAt')} | Msg: {str(x.get('lastRunMessage'))[:60]}")
