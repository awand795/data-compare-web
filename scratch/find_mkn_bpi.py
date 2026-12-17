import subprocess
import json

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "curl -s http://localhost:8081/api/api-schedulers"
]

res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
data = json.loads(res.stdout)

print("=== ALL SCHEDULERS MATCHING MKN or BPI ===")
for x in data:
    if "MKN" in x["name"] or "BPI" in x["name"]:
        print(f"[{x.get('groupName')}] {x['name']} | ID: {x['id']}")
