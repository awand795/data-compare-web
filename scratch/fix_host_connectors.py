import urllib.request
import json
import time

backend_url = "http://localhost:5300/api"
debezium_url = "http://localhost:8083/connectors"

print("1. Fetching all connections from backend...")
req = urllib.request.Request(f"{backend_url}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

for conn in connections:
    name = conn.get("name")
    if conn.get("useSsh"):
        print(f"Opening SSH tunnel for {name}...")
        test_req = urllib.request.Request(f"{backend_url}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req, timeout=15)
            data = json.loads(test_res.read().decode('utf-8'))
            print(f"  -> Result for {name}: success={data.get('success')}, message={data.get('message')[:60]}")
        except Exception as e:
            print(f"  -> Error testing {name}: {e}")

time.sleep(2)
print("\nDone warming up connections. Ready to update Debezium connectors.")
