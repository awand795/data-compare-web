import urllib.request
import json
import time

backend_api = "http://localhost:5300/api"
debezium_api = "http://localhost:8083/connectors"

print("Fetching connections from backend...")
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

# Connectors mapping: connection_name -> (connector_name, expected_port, password)
targets = {
    "P001-SSI-ERP": ("source-p001_ssi_erp-shared", 33557, "SsiJakarta"),
    "P003-MKN-ERP": ("source-p003_mkn_erp-shared", 33621, "MknJakarta"),
    "P011-BPI-ERP": ("source-p011_bpi_erp-shared", 45301, "SsiJakarta")
}

for conn in connections:
    name = conn.get("name")
    if name in targets:
        connector_name, port, password = targets[name]
        print(f"\n1. Force opening SSH tunnel for {name} on port {port}...")
        conn["sshLocalPort"] = port
        
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req)
            print(f"Tunnel result for {name}: {test_res.read().decode('utf-8')}")
        except Exception as e:
            print(f"Error opening tunnel for {name}: {e}")

        print(f"2. Updating Debezium config for {connector_name} (backend:{port})...")
        url = f"{debezium_api}/{connector_name}/config"
        try:
            get_req = urllib.request.Request(url)
            get_res = urllib.request.urlopen(get_req)
            cfg = json.loads(get_res.read().decode('utf-8'))
            cfg["database.hostname"] = "backend"
            cfg["database.port"] = str(port)
            if password:
                cfg["database.password"] = password
            
            put_req = urllib.request.Request(url, method="PUT")
            put_req.add_header('Content-Type', 'application/json')
            put_req.data = json.dumps(cfg).encode('utf-8')
            put_res = urllib.request.urlopen(put_req)
            print(f"Updated {connector_name}: {put_res.status}")
            
            restart_req = urllib.request.Request(f"{debezium_api}/{connector_name}/restart?includeTasks=true", method="POST")
            restart_res = urllib.request.urlopen(restart_req)
            print(f"Restarted {connector_name}: {restart_res.status}")
        except Exception as e:
            print(f"Error updating Debezium for {connector_name}: {e}")
