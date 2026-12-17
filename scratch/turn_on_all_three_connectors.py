import urllib.request
import json
import time

backend_api = "http://tasks.backend:8081/api"
debezium_api = "http://localhost:8083/connectors"

# Update connectors using exact configs requested by user
configs = {
    "source-p001_ssi_erp-shared": {
        "hostname": "tasks.backend",
        "port": "44353",
        "password": "SsiJakarta"
    },
    "source-p003_mkn_erp-shared": {
        "hostname": "tasks.backend",
        "port": "39157",
        "password": "MknJakarta"
    },
    "source-p011_bpi_erp-shared": {
        "hostname": "tasks.backend",
        "port": "45301",
        "password": "SsiJakarta"
    }
}

print("1. Updating backend connection metadata for SSI, MKN, BPI...")
try:
    req = urllib.request.Request(f"{backend_api}/connections")
    res = urllib.request.urlopen(req)
    conns = json.loads(res.read().decode('utf-8'))
    for c in conns:
        name = c.get("name")
        if name in ["P001-SSI-ERP", "P003-MKN-ERP", "P011-BPI-ERP"]:
            c["sshUser"] = "antoni"
            c["sshPort"] = 2233
            c["sshHost"] = "52.77.168.121"
            c["sshAuthMode"] = "key"
            if c.get("database"):
                c["database"] = c.get("database").strip()
            
            s_req = urllib.request.Request(f"{backend_api}/connections", method="POST")
            s_req.add_header('Content-Type', 'application/json')
            s_req.data = json.dumps(c).encode('utf-8')
            try:
                urllib.request.urlopen(s_req)
                print(f"  -> Saved metadata for {name}")
            except Exception as e:
                print(f"  -> Error saving {name}: {e}")
except Exception as e:
    print(f"Error reading backend connections: {e}")

time.sleep(2)

print("\n2. Updating Debezium Connectors & Restarting Tasks...")
for c_name, target in configs.items():
    url = f"{debezium_api}/{c_name}/config"
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode('utf-8'))
        
        cfg["database.hostname"] = target["hostname"]
        cfg["database.port"] = target["port"]
        cfg["database.password"] = target["password"]
        
        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        try:
            put_res = urllib.request.urlopen(put_req)
            print(f"  -> SUCCESS: Updated {c_name} to {target['hostname']}:{target['port']}")
        except urllib.error.HTTPError as e:
            print(f"  -> HTTP Error updating {c_name}: {e.code} - {e.read().decode('utf-8')[:100]}")
            
        r_req = urllib.request.Request(f"{debezium_api}/{c_name}/restart?includeTasks=true", method="POST")
        r_res = urllib.request.urlopen(r_req)
        print(f"  -> SUCCESS: Restarted {c_name}: {r_res.status}")
    except Exception as e:
        print(f"  -> Exception updating {c_name}: {e}")

print("\n3. Waiting for backend SSH auto-reconnect cycle & verifying statuses...")
for attempt in range(1, 4):
    time.sleep(5)
    print(f"\n--- Check Status (Attempt {attempt}) ---")
    for c_name in configs.keys():
        try:
            st_req = urllib.request.Request(f"{debezium_api}/{c_name}/status")
            st_res = urllib.request.urlopen(st_req)
            st = json.loads(st_res.read().decode('utf-8'))
            conn_st = st.get('connector', {}).get('state')
            tasks = st.get('tasks', [])
            task_st = tasks[0].get('state') if tasks else 'NO_TASKS'
            print(f"  {c_name}: Connector={conn_st}, Task[0]={task_st}")
        except Exception as e:
            print(f"  {c_name}: Error={e}")
