import urllib.request
import json
import time

backend_api = "http://tasks.backend:8081/api"
debezium_api = "http://localhost:8083/connectors"

targets = [
    {
        "conn_name": "P003-MKN-ERP",
        "connector": "source-p003_mkn_erp-shared",
        "port": 39157,
        "password": "MknJakarta"
    },
    {
        "conn_name": "P001-SSI-ERP",
        "connector": "source-p001_ssi_erp-shared",
        "port": 44353,
        "password": "SsiJakarta"
    },
    {
        "conn_name": "P011-BPI-ERP",
        "connector": "source-p011_bpi_erp-shared",
        "port": 45301,
        "password": "SsiJakarta"
    }
]

# Fetch backend connections
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))
conn_map = {c.get("name"): c for c in connections}

for t in targets:
    c_name = t["connector"]
    conn_name = t["conn_name"]
    port = t["port"]
    pwd = t["password"]
    
    print(f"\n================ Processing {conn_name} ({c_name}) ================")
    conn = conn_map.get(conn_name)
    if not conn:
        print(f"Connection {conn_name} not found in backend!")
        continue
        
    conn["sshUser"] = "antoni"
    conn["sshPort"] = 2233
    conn["sshHost"] = "52.77.168.121"
    conn["sshAuthMode"] = "key"
    conn["sshLocalPort"] = port
    if conn.get("database"):
        conn["database"] = conn.get("database").strip()
        
    # Save connection config
    s_req = urllib.request.Request(f"{backend_api}/connections", method="POST")
    s_req.add_header('Content-Type', 'application/json')
    s_req.data = json.dumps(conn).encode('utf-8')
    try:
        urllib.request.urlopen(s_req)
        print(f"1. Saved metadata for {conn_name} with sshLocalPort={port}")
    except Exception as e:
        print(f"1. Error saving metadata: {e}")
        
    # Trigger test connection to open SSH tunnel
    t_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
    t_req.add_header('Content-Type', 'application/json')
    t_req.data = json.dumps(conn).encode('utf-8')
    try:
        t_res = urllib.request.urlopen(t_req, timeout=15)
        t_data = json.loads(t_res.read().decode('utf-8'))
        print(f"2. Opened SSH Tunnel on port {port}: success={t_data.get('success')}, msg={t_data.get('message')}")
    except Exception as e:
        print(f"2. Exception opening tunnel: {e}")
        
    # NOW update Debezium config
    cfg_url = f"{debezium_api}/{c_name}/config"
    try:
        c_req = urllib.request.Request(cfg_url)
        c_res = urllib.request.urlopen(c_req)
        cfg = json.loads(c_res.read().decode('utf-8'))
        
        cfg["database.hostname"] = "tasks.backend"
        cfg["database.port"] = str(port)
        cfg["database.password"] = pwd
        
        put_req = urllib.request.Request(cfg_url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        put_res = urllib.request.urlopen(put_req)
        print(f"3. Debezium PUT config status: {put_res.status}")
        
        r_req = urllib.request.Request(f"{debezium_api}/{c_name}/restart?includeTasks=true", method="POST")
        r_res = urllib.request.urlopen(r_req)
        print(f"4. Debezium Restart status: {r_res.status}")
    except urllib.error.HTTPError as e:
        print(f"3/4. HTTPError updating Debezium: {e.code} - {e.read().decode('utf-8')[:120]}")
    except Exception as e:
        print(f"3/4. Exception updating Debezium: {e}")

time.sleep(3)
print("\n================ Final Statuses ================")
for t in targets:
    c_name = t["connector"]
    try:
        st_req = urllib.request.Request(f"{debezium_api}/{c_name}/status")
        st_res = urllib.request.urlopen(st_req)
        st = json.loads(st_res.read().decode('utf-8'))
        conn_st = st.get('connector', {}).get('state')
        tasks = st.get('tasks', [])
        task_st = tasks[0].get('state') if tasks else 'NO_TASKS'
        print(f"{c_name}: Connector={conn_st}, Task[0]={task_st}")
    except Exception as e:
        print(f"{c_name}: Status error: {e}")
