import urllib.request
import json

req = urllib.request.Request("http://127.0.0.1:8083/connectors")
with urllib.request.urlopen(req) as resp:
    connectors = json.loads(resp.read().decode('utf-8'))

trh_connectors = [c for c in connectors if 'trh_penjualan' in c]
print("TRH connectors:", trh_connectors)

for c in trh_connectors:
    req_c = urllib.request.Request(f"http://127.0.0.1:8083/connectors/{c}/config")
    with urllib.request.urlopen(req_c) as resp_c:
        cfg = json.loads(resp_c.read().decode('utf-8'))
        print(f"\n--- {c} ---")
        for k, v in cfg.items():
            print(f"  {k}: {v}")
