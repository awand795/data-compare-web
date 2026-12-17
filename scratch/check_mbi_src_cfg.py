import subprocess, json, urllib.request

remote_code = r'''import urllib.request, json

req = urllib.request.urlopen("http://127.0.0.1:8083/connectors/source-p201_mbi_erp_pos-shared/config")
cfg = json.load(req)
for k in sorted(cfg):
    if k != 'table.include.list':
        print(f"{k}: {cfg[k]}")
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
