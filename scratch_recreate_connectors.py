import json, urllib.request, time

BASE = "http://localhost:8083/connectors"
NAMES = ["source-p001_ssi_erp-shared", "source-p003_mkn_erp-shared"]

def http(method, url, body=None):
    req = urllib.request.Request(url, method=method)
    req.add_header("Content-Type", "application/json")
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req, data) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

for name in NAMES:
    print(f"=== {name} ===")
    # Get current config
    st, cfg_raw = http("GET", f"{BASE}/{name}/config")
    print("GET config:", st)
    cfg = json.loads(cfg_raw)
    # Delete
    st, _ = http("DELETE", f"{BASE}/{name}")
    print("DELETE:", st)
    # Wait for it to fully disappear
    for i in range(20):
        try:
            http("GET", f"{BASE}/{name}")
            time.sleep(2)
        except Exception:
            break
    time.sleep(2)
    # Recreate with same config
    payload = {"name": name, "config": cfg}
    st, resp = http("POST", BASE, payload)
    print("POST recreate:", st)
    print("Resp:", resp[:300])
    time.sleep(3)

# Final status check
time.sleep(10)
for name in NAMES:
    st, resp = http("GET", f"{BASE}/{name}/status")
    print(f"\n=== {name} status ===")
    print(resp)
