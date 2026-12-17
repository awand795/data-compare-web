import urllib.request
import json
import socket
from concurrent.futures import ThreadPoolExecutor

backend_api = "http://tasks.backend:8081/api"
debezium_api = "http://localhost:8083/connectors"

targets = {
    "source-p001_ssi_erp-shared": ("P001-SSI-ERP", "SsiJakarta"),
    "source-p003_mkn_erp-shared": ("P003-MKN-ERP", "MknJakarta"),
    "source-p011_bpi_erp-shared": ("P011-BPI-ERP", "SsiJakarta")
}

print("1. Fetching all connections from backend...")
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))
conn_map = {c.get("name"): c for c in connections}

for connector_name, (name, password) in targets.items():
    if name in conn_map:
        conn = conn_map[name]
        print(f"Triggering test-connection for {name}...")
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req)
            print(f"Result for {name}: {test_res.read().decode('utf-8')}")
        except Exception as e:
            print(f"Error testing {name}: {e}")

print("\n2. Scanning open ports on 'tasks.backend'...")

def check_port(port):
    s = socket.socket()
    s.settimeout(0.1)
    res = s.connect_ex(("tasks.backend", port))
    s.close()
    if res == 0 and port != 8081:
        return port
    return None

open_ports = []
with ThreadPoolExecutor(max_workers=100) as executor:
    results = executor.map(check_port, range(30000, 50000))
    for r in results:
        if r:
            open_ports.append(r)

print(f"Found open dynamic ports on tasks.backend: {open_ports}")

# Test ports directly via Debezium PUT validation!
for connector_name, (name, password) in targets.items():
    url = f"{debezium_api}/{connector_name}/config"
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode('utf-8'))
        
        success_port = None
        for p in open_ports:
            print(f"Trying port {p} for {connector_name}...")
            test_cfg = dict(cfg)
            test_cfg["database.hostname"] = "tasks.backend"
            test_cfg["database.port"] = str(p)
            if password:
                test_cfg["database.password"] = password
            
            put_req = urllib.request.Request(url, method="PUT")
            put_req.add_header('Content-Type', 'application/json')
            put_req.data = json.dumps(test_cfg).encode('utf-8')
            
            try:
                put_res = urllib.request.urlopen(put_req)
                if put_res.status == 200 or put_res.status == 201:
                    print(f"🎉 SUCCESS! Port {p} VALIDATED for {connector_name}!")
                    success_port = p
                    break
            except urllib.error.HTTPError as e:
                # 400 means wrong port/db connection failed
                pass
            except Exception as e:
                pass

        if success_port:
            restart_req = urllib.request.Request(f"{debezium_api}/{connector_name}/restart?includeTasks=true", method="POST")
            restart_res = urllib.request.urlopen(restart_req)
            print(f"Restarted {connector_name}: {restart_res.status}")
        else:
            print(f"❌ Could not find valid working port for {connector_name}")
    except Exception as e:
        print(f"Error handling {connector_name}: {e}")
