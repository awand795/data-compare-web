import urllib.request
import json
import time

backend_api = "http://tasks.backend:8081/api"
debezium_api = "http://localhost:8083/connectors"

targets = {
    "P001-SSI-ERP": 44353,
    "P003-MKN-ERP": 39157,
    "P011-BPI-ERP": 45301
}

print("Fetching connections from backend...")
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

for conn in connections:
    name = conn.get("name")
    if name in targets:
        port = targets[name]
        conn["sshLocalPort"] = port
        print(f"\nOpening SSH tunnel for {name} on port {port}...")
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req, timeout=20)
            data = json.loads(test_res.read().decode('utf-8'))
            print(f"Tunnel open result for {name}: success={data.get('success')}, message={data.get('message')}")
        except Exception as e:
            print(f"Error opening tunnel for {name}: {e}")

time.sleep(2)
