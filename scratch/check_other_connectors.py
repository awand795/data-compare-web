import subprocess, json, urllib.request

remote_code = r'''import json, urllib.request

connectors = [
    "source-p001_ssi_erp-shared",
    "source-p003_mkn_erp-shared",
    "source-p011_bpi_erp-shared",
    "source-p201_mbi_erp_pos-shared",
    "source-p203_mpi_erp_pos-shared"
]

for c in connectors:
    try:
        req = urllib.request.urlopen(f"http://127.0.0.1:8083/connectors/{c}/config")
        cfg = json.load(req)
        tbls = cfg.get("table.include.list", "").split(",")
        has_cabang = [t for t in tbls if "mhs_cabang" in t]
        print(f"{c}: {has_cabang}")
    except Exception as e:
        print(f"{c}: {e}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
