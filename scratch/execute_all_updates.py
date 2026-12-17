import json
import subprocess

def run_remote_python(script_content):
    cmd = [
        "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
        "-p", "8822", "-o", "StrictHostKeyChecking=no",
        "awanda@94.237.69.119",
        "python3"
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
    stdout, stderr = p.communicate(input=script_content)
    if p.returncode != 0:
        print("Remote Error:", stderr)
    return stdout

exec_script = '''
import urllib.request, json
from datetime import datetime, timedelta

base_url = "http://localhost:8081/api/api-schedulers"
req = urllib.request.Request(base_url)
with urllib.request.urlopen(req) as resp:
    all_schedulers = json.loads(resp.read().decode())

cabang_list = [x for x in all_schedulers if x.get("groupName") == "GET-DATA-MASTER-CABANG-HR"]
pegawai_list = [x for x in all_schedulers if x.get("groupName") == "GET-DATA-MASTER-PEGAWAI-HR"]

def get_pt(name):
    return name.split("->")[0].strip()

all_pts = sorted(list(set([get_pt(x["name"]) for x in cabang_list] + [get_pt(x["name"]) for x in pegawai_list])))
base_time = datetime.strptime("19:30", "%H:%M")

results = []
success_count = 0
fail_count = 0

for i, pt in enumerate(all_pts):
    c_time = base_time + timedelta(minutes=5 * i)
    p_time = c_time + timedelta(minutes=3)
    c_cron = f"0 {c_time.minute} {c_time.hour} * * *"
    p_cron = f"0 {p_time.minute} {p_time.hour} * * *"
    
    pt_c_items = [x for x in cabang_list if get_pt(x["name"]) == pt]
    pt_p_items = [x for x in pegawai_list if get_pt(x["name"]) == pt]
    
    # Update Cabang items
    for item in pt_c_items:
        old_cron = item.get("cronExpression")
        item["cronExpression"] = c_cron
        put_url = f"{base_url}/{item['id']}"
        put_req = urllib.request.Request(
            put_url,
            data=json.dumps(item).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="PUT"
        )
        try:
            with urllib.request.urlopen(put_req) as resp:
                res_data = json.loads(resp.read().decode())
                success_count += 1
                results.append({
                    "folder": "CABANG",
                    "pt": pt,
                    "name": item["name"],
                    "old_cron": old_cron,
                    "new_cron": res_data.get("cronExpression"),
                    "time": c_time.strftime("%H:%M"),
                    "status": "OK"
                })
        except Exception as e:
            fail_count += 1
            results.append({
                "folder": "CABANG",
                "pt": pt,
                "name": item["name"],
                "old_cron": old_cron,
                "new_cron": c_cron,
                "time": c_time.strftime("%H:%M"),
                "status": f"ERROR: {e}"
            })
            
    # Update Pegawai items
    for item in pt_p_items:
        old_cron = item.get("cronExpression")
        item["cronExpression"] = p_cron
        put_url = f"{base_url}/{item['id']}"
        put_req = urllib.request.Request(
            put_url,
            data=json.dumps(item).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="PUT"
        )
        try:
            with urllib.request.urlopen(put_req) as resp:
                res_data = json.loads(resp.read().decode())
                success_count += 1
                results.append({
                    "folder": "PEGAWAI",
                    "pt": pt,
                    "name": item["name"],
                    "old_cron": old_cron,
                    "new_cron": res_data.get("cronExpression"),
                    "time": p_time.strftime("%H:%M"),
                    "status": "OK"
                })
        except Exception as e:
            fail_count += 1
            results.append({
                "folder": "PEGAWAI",
                "pt": pt,
                "name": item["name"],
                "old_cron": old_cron,
                "new_cron": p_cron,
                "time": p_time.strftime("%H:%M"),
                "status": f"ERROR: {e}"
            })

print(f"Summary: Total: {len(results)} | Success: {success_count} | Failed: {fail_count}")
for r in results:
    print(f"[{r['folder']:<7}] [{r['status']:<4}] {r['pt']:<12} | {r['time']} ({r['new_cron']:<14}) | {r['name']}")
'''

print(run_remote_python(exec_script))
