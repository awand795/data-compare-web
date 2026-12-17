import urllib.request
import json
import re

debezium_api = "http://localhost:8083/connectors"
backend_api = "http://localhost:5300/api"

# Mapping connector -> (connection_name, password)
targets = {
    "source-p001_ssi_erp-shared": ("P001-SSI-ERP", "SsiJakarta"),
    "source-p003_mkn_erp-shared": ("P003-MKN-ERP", "MknJakarta"),
    "source-p011_bpi_erp-shared": ("P011-BPI-ERP", "SsiJakarta")
}

# Fetch connections from backend
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))
conn_map = {c.get("name"): c for c in connections}

for connector_name, (name, password) in targets.items():
    if name in conn_map:
        conn = conn_map[name]
        print(f"\n--- Processing {name} ({connector_name}) ---")
        
        # 1. Force test connection to open SSH tunnel
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(conn).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req)
            print(f"Test-connection result: {test_res.read().decode('utf-8')}")
        except Exception as e:
            print(f"Error testing connection: {e}")

# Now let's fetch backend logs to find the active ports
import subprocess
print("\nFetching backend logs to find active SSH tunnel ports...")
logs = subprocess.check_output("docker service logs darkosync_backend --since 2m 2>&1", shell=True).decode('utf-8')

# Find ports
# Patterns: "Routing Debezium through backend:PORT" or "SSH tunnel established: localhost:PORT"
matches = re.findall(r"localhost:(\d{4,5})", logs) + re.findall(r"backend:(\d{4,5})", logs)

print(f"Found active ports in logs: {matches}")

# Let's test which ports are actually open on tasks.backend right now
import socket
open_ports = []
for p_str in set(matches):
    p = int(p_str)
    s = socket.socket()
    s.settimeout(1)
    if s.connect_ex(("tasks.backend", p)) == 0:
        open_ports.append(p)
    s.close()

print(f"Open ports on tasks.backend: {open_ports}")

# Map connections to open ports
# We will test each open port to see which DB it belongs to, or update Debezium
# SSI: ssidarkoerp
# MKN: mkndarkoerp
# BPI: bpidarkoerp

for connector_name, (name, password) in targets.items():
    url = f"{debezium_api}/{connector_name}/config"
    req = urllib.request.Request(url)
    res = urllib.request.urlopen(req)
    cfg = json.loads(res.read().decode('utf-8'))
    dbname = cfg.get("database.dbname")
    
    # Try open ports to find which one works for this dbname
    working_port = None
    for p in open_ports:
        # Check if Postgres can connect
        import psycopg2
        try:
            pg = psycopg2.connect(
                host="tasks.backend",
                port=p,
                dbname=dbname,
                user=cfg.get("database.user"),
                password=password,
                connect_timeout=2
            )
            pg.close()
            print(f"Port {p} MATCHED database {dbname}!")
            working_port = p
            break
        except Exception as e:
            pass

    if working_port:
        print(f"Updating {connector_name} to tasks.backend:{working_port}...")
        cfg["database.hostname"] = "tasks.backend"
        cfg["database.port"] = str(working_port)
        if password:
            cfg["database.password"] = password
        
        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        put_res = urllib.request.urlopen(put_req)
        print(f"SUCCESS: Updated {connector_name}: {put_res.status}")
        
        restart_req = urllib.request.Request(f"{debezium_api}/{connector_name}/restart?includeTasks=true", method="POST")
        restart_res = urllib.request.urlopen(restart_req)
        print(f"SUCCESS: Restarted {connector_name}: {restart_res.status}")
    else:
        print(f"WARNING: Could not find working port for {connector_name} ({dbname})")
