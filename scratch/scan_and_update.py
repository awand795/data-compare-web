import urllib.request
import json
import socket

debezium_url = "http://localhost:8083/connectors"
backend_url = "http://tasks.backend:8081/api"

print("1. Fetching connections from backend...")
try:
    res = urllib.request.urlopen(f"{backend_url}/connections")
    conns = json.loads(res.read().decode())
    for c in conns:
        if c.get("useSsh"):
            print("  Warming up tunnel for:", c.get("name"))
            req = urllib.request.Request(f"{backend_url}/test-connection", method="POST")
            req.add_header("Content-Type", "application/json")
            req.data = json.dumps(c).encode()
            try:
                r = urllib.request.urlopen(req)
                print("  -> Result:", r.read().decode()[:80])
            except Exception as e:
                print("  -> Error:", e)
except Exception as e:
    print("Error fetching connections:", e)

print("\n2. Fast scanning open ports on tasks.backend...")
open_ports = []
for p in range(30000, 50000):
    s = socket.socket()
    s.settimeout(0.02)
    if s.connect_ex(("tasks.backend", p)) == 0 and p != 8081:
        open_ports.append(p)
    s.close()

print(f"Found open ports: {open_ports}")

targets = {
    "source-p001_ssi_erp-shared": "SsiJakarta",
    "source-p003_mkn_erp-shared": "MknJakarta",
    "source-p011_bpi_erp-shared": "SsiJakarta"
}

for name, password in targets.items():
    url = f"{debezium_url}/{name}/config"
    try:
        res = urllib.request.urlopen(url)
        cfg = json.loads(res.read().decode())
        
        working_port = None
        for p in open_ports:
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
                if put_res.status in (200, 201):
                    working_port = p
                    print(f"SUCCESS: Connector {name} updated to port {p}")
                    break
            except Exception:
                pass
                
        if working_port:
            restart_req = urllib.request.Request(f"{debezium_url}/{name}/restart?includeTasks=true", method="POST")
            restart_res = urllib.request.urlopen(restart_req)
            print(f"Restarted {name}: status={restart_res.status}")
        else:
            print(f"Could not find valid working port for {name}")
    except Exception as e:
        print(f"Error for {name}: {e}")
