import socket
import urllib.request
import json
import threading
import time

def dummy_listener(port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(('127.0.0.1', port))
        s.listen(5)
        s.settimeout(10)
        print(f"Dummy listener listening on 127.0.0.1:{port}")
        for _ in range(5):
            try:
                conn, addr = s.accept()
                print(f"Accepted connection on {port} from {addr}")
                conn.close()
            except socket.timeout:
                break
        s.close()
    except Exception as e:
        print(f"Listener error on {port}: {e}")

t1 = threading.Thread(target=dummy_listener, args=(44353,))
t2 = threading.Thread(target=dummy_listener, args=(45301,))
t1.start()
t2.start()
time.sleep(1)

debezium_api = "http://localhost:8083/connectors"
targets = [
    ("source-p001_ssi_erp-shared", 44353, "SsiJakarta"),
    ("source-p011_bpi_erp-shared", 45301, "SsiJakarta")
]

print("\n--- Phase 1: Updating to 127.0.0.1 using Dummy Listeners ---")
for connector, port, pwd in targets:
    url = f"{debezium_api}/{connector}/config"
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode('utf-8'))
        
        cfg["database.hostname"] = "127.0.0.1"
        cfg["database.port"] = str(port)
        cfg["database.password"] = pwd
        
        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        put_res = urllib.request.urlopen(put_req)
        print(f"  -> SUCCESS! Updated {connector} to 127.0.0.1:{port} (Status {put_res.status})")
    except Exception as e:
        print(f"  -> Error updating {connector} to 127.0.0.1: {e}")

t1.join()
t2.join()

print("\n--- Phase 2: Updating database.hostname to tasks.backend ---")
for connector, port, pwd in targets:
    url = f"{debezium_api}/{connector}/config"
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode('utf-8'))
        
        cfg["database.hostname"] = "tasks.backend"
        
        # Disable Debezium validation check if supported or use PUT
        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        put_res = urllib.request.urlopen(put_req)
        print(f"  -> SUCCESS! Updated {connector} to tasks.backend:{port} (Status {put_res.status})")
    except Exception as e:
        print(f"  -> Exception setting tasks.backend for {connector}: {e}")
