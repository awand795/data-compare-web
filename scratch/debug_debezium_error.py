import urllib.request
import json

debezium_api = "http://localhost:8083/connectors"

def check_error(name):
    url = f"{debezium_api}/{name}/config"
    req = urllib.request.Request(url)
    res = urllib.request.urlopen(req)
    cfg = json.loads(res.read().decode('utf-8'))
    cfg["database.hostname"] = "backend"
    put_req = urllib.request.Request(url, method="PUT")
    put_req.add_header('Content-Type', 'application/json')
    put_req.data = json.dumps(cfg).encode('utf-8')
    try:
        put_res = urllib.request.urlopen(put_req)
        print(f"Updated {name}: {put_res.status}")
    except urllib.error.HTTPError as e:
        print(f"HTTPError for {name}: {e.code}")
        print(e.read().decode('utf-8'))

check_error("source-p001_ssi_erp-shared")
