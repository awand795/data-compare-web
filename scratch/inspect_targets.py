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

target = [x for x in data if x.get("groupName") in ["GET-DATA-MASTER-CABANG-HR", "GET-DATA-MASTER-PEGAWAI-HR"]]
for pt in ["SSI", "MKN", "BPI"]:
    print(f"=== {pt} ===")
    for x in sorted([t for t in target if t["name"].startswith(pt + " ->")], key=lambda k: (k.get("groupName"), k["name"])):
        print(f"[{x.get('groupName')}] {x['name']} | ID: {x['id']} | Cron: {x.get('cronExpression')}")

others = [x for x in target if not (x["name"].startswith("SSI ->") or x["name"].startswith("MKN ->") or x["name"].startswith("BPI ->"))]
print(f"\n=== OTHER PTS (Total {len(others)}) ===")
for x in sorted(others, key=lambda k: (k["name"].split("->")[0].strip(), k.get("groupName"))):
    print(f"[{x.get('groupName')}] {x['name']} | ID: {x['id']} | Cron: {x.get('cronExpression')}")
