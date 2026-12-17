import urllib.request
import json

req = urllib.request.Request("http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
with urllib.request.urlopen(req) as resp:
    cfg = json.loads(resp.read().decode('utf-8'))

print("=== CONFIG OF source-p001_ssi_erp-shared ===")
for k, v in sorted(cfg.items()):
    print(f"  {k}: {v}")
