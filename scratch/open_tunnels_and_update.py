import urllib.request
import json
import time

backend_api = "http://localhost:5300/api"
debezium_api = "http://localhost:8083/connectors"

print("1. Fetching all connections from backend...")
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

targets = {
    "P001-SSI-ERP": ("source-p001_ssi_erp-shared", 33557, "SsiJakarta"),
    "P003-MKN-ERP": ("source-p003_mkn_erp-shared", 33621, "MknJakarta"),
    "P011-BPI-ERP": ("source-p011_bpi_erp-shared", 45301, "SsiJakarta")
}

for conn in connections:
    name = conn.get("name")
    if name in targets:
        connector_name, port, password = targets[name]
        print(f"\nForce opening SSH tunnel for {name} on port {port}...")
        conn["sshLocalPort"] = port
        
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req)
            print(f"Tunnel result for {name}: {test_res.read().decode('utf-8')}")
        except Exception as e:
            print(f"Error opening tunnel for {name}: {e}")

print("\n2. Updating Debezium Connectors with 'tasks.backend'...")

def update_connector(name, hostname, port, password=None):
    print(f"Updating {name} to {hostname}:{port}...")
    url = f"{debezium_api}/{name}/config"
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode('utf-8'))
        cfg["database.hostname"] = hostname
        if port is not None:
            cfg["database.port"] = str(port)
        if password:
            cfg["database.password"] = password
        
        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        put_res = urllib.request.urlopen(put_req)
        print(f"SUCCESS: Updated {name}: {put_res.status}")
        
        # Restart connector task
        restart_req = urllib.request.Request(f"{debezium_api}/{name}/restart?includeTasks=true", method="POST")
        restart_res = urllib.request.urlopen(restart_req)
        print(f"SUCCESS: Restarted {name}: {restart_res.status}")
    except urllib.error.HTTPError as e:
        print(f"HTTPError updating {name}: {e.code}")
        print(e.read().decode('utf-8'))
    except Exception as e:
        print(f"Error updating {name}: {e}")

# MKN (tasks.backend, 33621, MknJakarta)
update_connector("source-p003_mkn_erp-shared", "tasks.backend", 33621, "MknJakarta")

# SSI (tasks.backend, 33557, SsiJakarta)
update_connector("source-p001_ssi_erp-shared", "tasks.backend", 33557, "SsiJakarta")

# BPI (tasks.backend, 45301, SsiJakarta)
update_connector("source-p011_bpi_erp-shared", "tasks.backend", 45301, "SsiJakarta")
