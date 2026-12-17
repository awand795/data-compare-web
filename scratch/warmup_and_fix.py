import urllib.request
import json
import time

backend_api = "http://localhost:5300/api"
debezium_api = "http://localhost:8083/connectors"

print("1. Fetching connections from backend...")
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

ssh_ports = {}

for conn in connections:
    name = conn.get("name")
    if conn.get("useSsh"):
        print(f"Opening SSH tunnel for {name} (ID: {conn.get('id')})...")
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req)
            data = json.loads(test_res.read().decode('utf-8'))
            print(f"  -> Result: success={data.get('success')}, message={data.get('message')}")
        except Exception as e:
            print(f"  -> Error testing {name}: {e}")

print("\n2. Discovering assigned SSH listening ports inside Debezium container...")
# We can check ports inside darkosync_debezium container by attempting connection or reading logs
# Let's update connectors using tasks.backend
targets = {
    "P001-SSI-ERP": ("source-p001_ssi_erp-shared", "SsiJakarta"),
    "P003-MKN-ERP": ("source-p003_mkn_erp-shared", "MknJakarta"),
    "P011-BPI-ERP": ("source-p011_bpi_erp-shared", "SsiJakarta")
}

for conn in connections:
    name = conn.get("name")
    if name in targets:
        connector_name, password = targets[name]
        url = f"{debezium_api}/{connector_name}/config"
        try:
            req = urllib.request.Request(url)
            res = urllib.request.urlopen(req)
            cfg = json.loads(res.read().decode('utf-8'))
            print(f"\nCurrent config for {connector_name}: hostname={cfg.get('database.hostname')}, port={cfg.get('database.port')}")
        except Exception as e:
            print(f"Error fetching config for {connector_name}: {e}")
