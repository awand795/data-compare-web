import urllib.request
import json
import time

backend_api = "http://tasks.backend:8081/api"
debezium_api = "http://localhost:8083/connectors"

targets = {
    "P001-SSI-ERP": ("source-p001_ssi_erp-shared", 44353, "SsiJakarta"),
    "P003-MKN-ERP": ("source-p003_mkn_erp-shared", 39157, "MknJakarta"),
    "P011-BPI-ERP": ("source-p011_bpi_erp-shared", 45301, "SsiJakarta")
}

print("=== STEP 1: Opening SSH Tunnels in Backend ===")
try:
    req = urllib.request.Request(f"{backend_api}/connections")
    res = urllib.request.urlopen(req, timeout=10)
    connections = json.loads(res.read().decode('utf-8'))
    conn_map = {c.get("name"): c for c in connections}

    for name, (connector_name, port, password) in targets.items():
        if name in conn_map:
            conn = conn_map[name]
            conn["sshLocalPort"] = port
            print(f"Triggering SSH tunnel for {name} on port {port}...")
            test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
            test_req.add_header('Content-Type', 'application/json')
            test_req.data = json.dumps(conn).encode('utf-8')
            try:
                test_res = urllib.request.urlopen(test_req, timeout=15)
                data = json.loads(test_res.read().decode('utf-8'))
                print(f"  -> {name} SSH Result: success={data.get('success')}, message={data.get('message')[:80]}")
            except Exception as e:
                print(f"  -> Error triggering SSH for {name}: {e}")
except Exception as e:
    print(f"Error fetching connections from backend: {e}")

time.sleep(2)

print("\n=== STEP 2: Updating Debezium Connectors ===")
for name, (connector_name, port, password) in targets.items():
    url = f"{debezium_api}/{connector_name}/config"
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode('utf-8'))
        
        # Use tasks.backend so Debezium can route directly through overlay network
        cfg["database.hostname"] = "tasks.backend"
        cfg["database.port"] = str(port)
        if password:
            cfg["database.password"] = password
            
        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        put_res = urllib.request.urlopen(put_req)
        print(f"  -> Updated {connector_name} config to tasks.backend:{port} (Status {put_res.status})")
        
        # Restart connector & tasks
        restart_req = urllib.request.Request(f"{debezium_api}/{connector_name}/restart?includeTasks=true", method="POST")
        restart_res = urllib.request.urlopen(restart_req)
        print(f"  -> Restarted {connector_name} (Status {restart_res.status})")
    except urllib.error.HTTPError as e:
        print(f"  -> HTTP Error updating {connector_name}: {e.code}")
        print(e.read().decode('utf-8'))
    except Exception as e:
        print(f"  -> Exception updating {connector_name}: {e}")

print("\n=== STEP 3: Checking Final Statuses ===")
time.sleep(4)
for name, (connector_name, port, password) in targets.items():
    try:
        st_req = urllib.request.Request(f"{debezium_api}/{connector_name}/status")
        st_res = urllib.request.urlopen(st_req)
        st = json.loads(st_res.read().decode('utf-8'))
        conn_state = st.get('connector', {}).get('state')
        tasks = st.get('tasks', [])
        task_state = tasks[0].get('state') if tasks else 'NO_TASKS'
        trace = tasks[0].get('trace', '')[:120] if tasks and task_state == 'FAILED' else ''
        print(f"  -> {connector_name}: Connector={conn_state}, Task[0]={task_state}")
        if trace:
            print(f"     Trace snippet: {trace}")
    except Exception as e:
        print(f"  -> Error fetching status for {connector_name}: {e}")
