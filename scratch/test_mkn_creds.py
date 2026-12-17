import urllib.request
import json
import time

backend_api = "http://tasks.backend:8081/api"
debezium_api = "http://localhost:8083/connectors"

# Fetch backend connections
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))
conn_map = {c.get("name"): c for c in connections}

live_host = "mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com"
live_pwd = "MknJakarta"

targets = [
    ("P001-SSI-ERP", "source-p001_ssi_erp-shared", 44353, "ssidarkoerp"),
    ("P011-BPI-ERP", "source-p011_bpi_erp-shared", 45301, "bpidarkoerp"),
    ("P003-MKN-ERP", "source-p003_mkn_erp-shared", 39157, "mkndarkoerp")
]

for conn_name, c_name, port, db_name in targets:
    print(f"\n================ Processing {conn_name} ================")
    conn = conn_map.get(conn_name)
    if not conn:
        print(f"Connection {conn_name} not found!")
        continue
        
    conn["host"] = live_host
    conn["port"] = 8832
    conn["username"] = "dbadmin"
    conn["password"] = live_pwd
    conn["sshUser"] = "antoni"
    conn["sshPort"] = 2233
    conn["sshHost"] = "52.77.168.121"
    conn["sshAuthMode"] = "key"
    conn["sshLocalPort"] = port
    conn["database"] = db_name
    
    # Save connection
    s_req = urllib.request.Request(f"{backend_api}/connections", method="POST")
    s_req.add_header('Content-Type', 'application/json')
    s_req.data = json.dumps(conn).encode('utf-8')
    try:
        urllib.request.urlopen(s_req)
        print(f"1. Saved metadata with host={live_host}, sshLocalPort={port}")
    except Exception as e:
        print(f"1. Error saving metadata: {e}")

    # Test connection to open SSH tunnel
    t_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
    t_req.add_header('Content-Type', 'application/json')
    t_req.data = json.dumps(conn).encode('utf-8')
    try:
        t_res = urllib.request.urlopen(t_req, timeout=15)
        t_data = json.loads(t_res.read().decode('utf-8'))
        print(f"2. SSH Tunnel on port {port}: success={t_data.get('success')}, msg={t_data.get('message')}")
    except Exception as e:
        print(f"2. Exception opening tunnel: {e}")

    # Update Debezium config
    cfg_url = f"{debezium_api}/{c_name}/config"
    try:
        c_req = urllib.request.Request(cfg_url)
        c_res = urllib.request.urlopen(c_req)
        cfg = json.loads(c_res.read().decode('utf-8'))
        
        cfg["database.hostname"] = "tasks.backend"
        cfg["database.port"] = str(port)
        cfg["database.password"] = live_pwd
        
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
print("\n================ Final Connector & Task Statuses ================")
for conn_name, c_name, port, db_name in targets:
    try:
        st_req = urllib.request.Request(f"{debezium_api}/{c_name}/status")
        st_res = urllib.request.urlopen(st_req)
        st = json.loads(st_res.read().decode('utf-8'))
        conn_st = st.get('connector', {}).get('state')
        tasks = st.get('tasks', [])
        task_st = tasks[0].get('state') if tasks else 'NO_TASKS'
        print(f"🎉 {c_name}: Connector={conn_st}, Task[0]={task_st}")
    except Exception as e:
        print(f"{c_name}: Error getting status: {e}")
