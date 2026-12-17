import socket
import urllib.request
import json
import threading
import time

# 1. Start temporary dummy listeners for ports 44353 and 45301
def dummy_server(port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(('0.0.0.0', port))
        s.listen(5)
        s.settimeout(15)
        print(f"Dummy listener active on 0.0.0.0:{port}")
        for _ in range(3):
            try:
                conn, addr = s.accept()
                print(f"  -> Dummy listener on {port} accepted connection from {addr}")
                # Close immediately after handshake
                conn.close()
            except socket.timeout:
                break
        s.close()
    except Exception as e:
        print(f"Dummy listener error on {port}: {e}")

t1 = threading.Thread(target=dummy_server, args=(44353,))
t2 = threading.Thread(target=dummy_server, args=(45301,))
t1.start()
t2.start()

time.sleep(1)

# 2. Update Debezium connector configs
debezium_api = "http://localhost:8083/connectors"
updates = [
    ("source-p001_ssi_erp-shared", "44353", "SsiJakarta"),
    ("source-p011_bpi_erp-shared", "45301", "SsiJakarta"),
    ("source-p003_mkn_erp-shared", "39157", "MknJakarta")
]

print("\n--- Updating Debezium Configs ---")
for connector, port, pwd in updates:
    url = f"{debezium_api}/{connector}/config"
    try:
        req = urllib.request.Request(url)
        res = urllib.request.urlopen(req)
        cfg = json.loads(res.read().decode('utf-8'))
        
        cfg["database.hostname"] = "tasks.backend"
        cfg["database.port"] = port
        cfg["database.password"] = pwd
        
        put_req = urllib.request.Request(url, method="PUT")
        put_req.add_header('Content-Type', 'application/json')
        put_req.data = json.dumps(cfg).encode('utf-8')
        
        put_res = urllib.request.urlopen(put_req)
        print(f"🎉 SUCCESS! Updated {connector} to tasks.backend:{port} (Status {put_res.status})")
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP Error updating {connector}: {e.code}")
        print(e.read().decode('utf-8'))
    except Exception as e:
        print(f"❌ Error updating {connector}: {e}")

t1.join()
t2.join()
