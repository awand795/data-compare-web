import urllib.request
import json
import time

connector = "source-p003_mkn_erp-shared"
debezium_api = "http://localhost:8083/connectors"

print(f"Updating {connector}...")
url = f"{debezium_api}/{connector}/config"
req = urllib.request.Request(url)
res = urllib.request.urlopen(req)
cfg = json.loads(res.read().decode('utf-8'))

cfg["database.hostname"] = "tasks.backend"
cfg["database.port"] = "39157"
cfg["database.password"] = "MknJakarta"

put_req = urllib.request.Request(url, method="PUT")
put_req.add_header('Content-Type', 'application/json')
put_req.data = json.dumps(cfg).encode('utf-8')

try:
    put_res = urllib.request.urlopen(put_req)
    print(f"Updated {connector}: {put_res.status}")
    
    restart_req = urllib.request.Request(f"{debezium_api}/{connector}/restart?includeTasks=true", method="POST")
    restart_res = urllib.request.urlopen(restart_req)
    print(f"Restarted {connector}: {restart_res.status}")
    
    time.sleep(3)
    st_req = urllib.request.Request(f"{debezium_api}/{connector}/status")
    st_res = urllib.request.urlopen(st_req)
    st = json.loads(st_res.read().decode('utf-8'))
    print(f"Status: Connector={st.get('connector', {}).get('state')}, Task={st.get('tasks', [{}])[0].get('state')}")
except urllib.error.HTTPError as e:
    print(f"HTTPError: {e.code}")
    print(e.read().decode('utf-8'))
except Exception as e:
    print(f"Error: {e}")
