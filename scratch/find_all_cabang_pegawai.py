import json
import subprocess

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3"
]

script = '''
import urllib.request, json

for ep in ["/api/schedules", "/api/api-builder", "/api/api-schedulers"]:
    try:
        with urllib.request.urlopen(f"http://localhost:8081{ep}") as r:
            data = json.loads(r.read().decode())
            print(f"=== {ep} (Total: {len(data)}) ===")
            for x in data:
                name = x.get("name", "")
                grp = x.get("groupName", "")
                cron = x.get("cronExpression", "")
                if any(k in (name + grp).upper() for k in ["CABANG", "PEGAWAI"]):
                    print(f"[{grp}] {name} -> {cron}")
    except Exception as e:
        print(f"=== {ep} Error: {e} ===")
'''

p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
out, err = p.communicate(input=script)
print(out)
if err:
    print("Err:", err)
