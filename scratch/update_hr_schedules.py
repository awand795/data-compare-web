import json
import subprocess
from datetime import datetime, timedelta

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
        print("Error:", stderr)
    return stdout

remote_script = '''
import urllib.request, json
from datetime import datetime, timedelta

url = "http://localhost:8081/api/api-schedulers"
req = urllib.request.Request(url)
with urllib.request.urlopen(req) as resp:
    all_schedulers = json.loads(resp.read().decode())

cabang_list = [x for x in all_schedulers if x.get("groupName") == "GET-DATA-MASTER-CABANG-HR"]
pegawai_list = [x for x in all_schedulers if x.get("groupName") == "GET-DATA-MASTER-PEGAWAI-HR"]

def get_pt(name):
    return name.split("->")[0].strip()

all_pts = sorted(list(set([get_pt(x["name"]) for x in cabang_list] + [get_pt(x["name"]) for x in pegawai_list])))

base_time = datetime.strptime("19:30", "%H:%M")

schedule_plan = []
for i, pt in enumerate(all_pts):
    c_time = base_time + timedelta(minutes=5 * i)
    p_time = c_time + timedelta(minutes=3)
    c_cron = f"0 {c_time.minute} {c_time.hour} * * *"
    p_cron = f"0 {p_time.minute} {p_time.hour} * * *"
    
    pt_c_items = [x for x in cabang_list if get_pt(x["name"]) == pt]
    pt_p_items = [x for x in pegawai_list if get_pt(x["name"]) == pt]
    
    schedule_plan.append({
        "pt": pt,
        "c_time": c_time.strftime("%H:%M"),
        "c_cron": c_cron,
        "c_items": pt_c_items,
        "p_time": p_time.strftime("%H:%M"),
        "p_cron": p_cron,
        "p_items": pt_p_items
    })

print(f"Total PT: {len(schedule_plan)}")
for sp in schedule_plan:
    print(f"PT: {sp['pt']:<15} | Cabang: {sp['c_time']} ({sp['c_cron']}) [{len(sp['c_items'])} items] | Pegawai: {sp['p_time']} ({sp['p_cron']}) [{len(sp['p_items'])} items]")
'''

print(run_remote_python(remote_script))
