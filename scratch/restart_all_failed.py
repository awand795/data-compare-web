import urllib.request
import json

debezium_api = "http://localhost:8083/connectors"

req = urllib.request.Request(f"{debezium_api}?expand=status")
res = urllib.request.urlopen(req)
all_connectors = json.loads(res.read().decode('utf-8'))

print("=== Restarting all failed connectors and tasks ===")
for conn_name, data in all_connectors.items():
    st = data.get("status", {})
    conn_state = st.get("connector", {}).get("state")
    tasks = st.get("tasks", [])
    has_failed = conn_state == "FAILED" or any(t.get("state") == "FAILED" for t in tasks)
    
    if has_failed:
        print(f"Restarting {conn_name} (Connector={conn_state}, Task0={tasks[0].get('state') if tasks else 'N/A'})...")
        try:
            r_req = urllib.request.Request(f"{debezium_api}/{conn_name}/restart?includeTasks=true", method="POST")
            r_res = urllib.request.urlopen(r_req)
            print(f"  -> Restarted {conn_name}: {r_res.status}")
        except Exception as e:
            print(f"  -> Failed to restart {conn_name}: {e}")
