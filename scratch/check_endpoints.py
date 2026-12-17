import subprocess
import json

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no", "-n",
    "awanda@94.237.69.119",
    "curl -s http://localhost:8081/api/endpoints"
]

res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
if res.returncode == 0:
    try:
        data = json.loads(res.stdout)
        print("api_endpoints count:", len(data))
        for x in data:
            if any(k in (x.get("groupName") or "").upper() for k in ["CABANG", "PEGAWAI", "HR"]):
                print(f"ID: {x.get('id')} | Group: {x.get('groupName')} | Cron: {x.get('cronExpression')} | Name: {x.get('name')}")
    except Exception as e:
        print("Parse error:", e, res.stdout[:200])
else:
    print("Error:", res.stderr)
