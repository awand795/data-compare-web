import subprocess
import json
from collections import defaultdict

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no", "-n",
    "awanda@94.237.69.119",
    "curl -s http://localhost:8081/api/api-schedulers"
]

res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
data = json.loads(res.stdout)

cabang = [x for x in data if "CABANG" in (x.get("groupName") or "").upper()]
pegawai = [x for x in data if "PEGAWAI" in (x.get("groupName") or "").upper()]

def get_pt(name):
    if "->" in name:
        return name.split("->")[0].strip()
    return "UNKNOWN"

pt_cabang = defaultdict(list)
for x in cabang:
    pt_cabang[get_pt(x["name"])].append(x)

pt_pegawai = defaultdict(list)
for x in pegawai:
    pt_pegawai[get_pt(x["name"])].append(x)

all_pts = sorted(set(list(pt_cabang.keys()) + list(pt_pegawai.keys())))
print(f"Total PTs found: {len(all_pts)}")
for pt in all_pts:
    c_count = len(pt_cabang.get(pt, []))
    p_count = len(pt_pegawai.get(pt, []))
    print(f"PT: {pt:<15} | Cabang items: {c_count} | Pegawai items: {p_count}")
