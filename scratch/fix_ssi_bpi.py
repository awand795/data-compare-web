import urllib.request
import json
import time

backend_api = "http://tasks.backend:8081/api"
debezium_api = "http://localhost:8083/connectors"

targets = {
    "P001-SSI-ERP": ("source-p001_ssi_erp-shared", 44353, "SsiJakarta"),
    "P011-BPI-ERP": ("source-p011_bpi_erp-shared", 45301, "SsiJakarta")
}

req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

for conn in connections:
    name = conn.get("name")
    if name in targets:
        connector_name, target_port, password = targets[name]
        
        # Clean DB name and parameters
        if conn.get("database"):
            conn["database"] = conn.get("database").strip()
        conn["sshUser"] = "antoni"
        conn["sshPort"] = 2233
        conn["sshHost"] = "52.77.168.121"
        conn["sshAuthMode"] = "key"
        conn["sshLocalPort"] = target_port
        
        print(f"\n--- Cleaning & saving config for {name} ---")
        print(f"DB: '{conn.get('database')}', Host: '{conn.get('host')}:{conn.get('port')}'")
        
        save_req = urllib.request.Request(f"{backend_api}/connections", method="POST")
        save_req.add_header('Content-Type', 'application/json')
        save_req.data = json.dumps(conn).encode('utf-8')
        try:
            save_res = urllib.request.urlopen(save_req)
            print(f"  -> Saved clean config for {name}")
        except Exception as e:
            print(f"  -> Error saving connection {name}: {e}")
            
        print(f"Opening SSH tunnel for {name} on port {target_port}...")
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req, timeout=20)
            data = json.loads(test_res.read().decode('utf-8'))
            print(f"  -> {name} Result: success={data.get('success')}, message={data.get('message')}")
        except Exception as e:
            print(f"  -> Exception opening tunnel for {name}: {e}")

time.sleep(2)
