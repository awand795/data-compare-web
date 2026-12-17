import urllib.request
import json
import time

# Run from the server host (Debezium Connect exposed on localhost:8083)
debezium_api = "http://localhost:8083/connectors"

# Current SSH tunnel ports actually listening in the backend container
# (from backend logs: Startup initialized SSH tunnel)
#   SSI -> ssidarkoerpdb  -> 34281
#   MKN -> mkndarkoerpdb  -> 39139
#   BPI -> ssidarkoerpdb  -> 35941
targets = {
    "source-p001_ssi_erp-shared": 34281,
    "source-p003_mkn_erp-shared": 39139,
    "source-p011_bpi_erp-shared": 35941,
}

for c_name, port in targets.items():
    url = f"{debezium_api}/{c_name}/config"
    print(f"\n=== {c_name} -> tasks.backend:{port} ===")
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode("utf-8"))
        print(f"  Old host/port: {cfg.get('database.hostname')}:{cfg.get('database.port')}")

        # ONLY change hostname + port. Password and all other settings untouched.
        cfg["database.hostname"] = "tasks.backend"
        cfg["database.port"] = str(port)

        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header("Content-Type", "application/json")
        put_req.data = json.dumps(cfg).encode("utf-8")
        put_res = urllib.request.urlopen(put_req)
        print(f"  Config updated: HTTP {put_res.status}")

        r_req = urllib.request.Request(f"{debezium_api}/{c_name}/restart?includeTasks=true", method="POST")
        r_res = urllib.request.urlopen(r_req)
        print(f"  Connector restarted: HTTP {r_res.status}")
    except urllib.error.HTTPError as e:
        print(f"  HTTP Error: {e.code} - {e.read().decode('utf-8')[:200]}")
    except Exception as e:
        print(f"  Exception: {e}")

print("\nWaiting 8s for tasks to (re)start...")
time.sleep(8)

print("\n=== Final Status ===")
for c_name in targets:
    try:
        st_req = urllib.request.Request(f"{debezium_api}/{c_name}/status")
        st_res = urllib.request.urlopen(st_req)
        st = json.loads(st_res.read().decode("utf-8"))
        conn_state = st.get("connector", {}).get("state")
        tasks = st.get("tasks", [])
        task_state = tasks[0].get("state") if tasks else "NO_TASKS"
        trace = tasks[0].get("trace", "")[:300] if tasks and task_state == "FAILED" else ""
        print(f"  {c_name}: Connector={conn_state}, Task[0]={task_state}")
        if trace:
            print(f"    Trace: {trace}")
    except Exception as e:
        print(f"  {c_name}: Error={e}")
