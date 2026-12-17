import subprocess
import json

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no", "-n",
    "awanda@94.237.69.119",
    "curl -s http://localhost:8081/api/api-schedulers"
]

res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
if res.returncode != 0:
    print("SSH Error:", res.stderr)
    exit(1)

data = json.loads(res.stdout)
cabang = [x for x in data if "CABANG" in (x.get("groupName") or "").upper()]
pegawai = [x for x in data if "PEGAWAI" in (x.get("groupName") or "").upper()]

print(f"=== CABANG ({len(cabang)}) ===")
for x in sorted(cabang, key=lambda k: k["name"]):
    print(f"ID: {x['id']} | Group: {x.get('groupName')} | Cron: {x.get('cronExpression')} | Name: {x['name']}")

print(f"\n=== PEGAWAI ({len(pegawai)}) ===")
for x in sorted(pegawai, key=lambda k: k["name"]):
    print(f"ID: {x['id']} | Group: {x.get('groupName')} | Cron: {x.get('cronExpression')} | Name: {x['name']}")
