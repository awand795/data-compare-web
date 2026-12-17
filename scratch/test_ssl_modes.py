import urllib.request
import json
import time

backend_api = "http://tasks.backend:8081/api"

targets = {
    "P001-SSI-ERP": 44353,
    "P011-BPI-ERP": 45301
}

req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

ssl_modes = ["prefer", "require", "allow", "disable"]

for conn in connections:
    name = conn.get("name")
    if name in targets:
        port = targets[name]
        conn["sshUser"] = "antoni"
        conn["sshPort"] = 2233
        conn["sshHost"] = "52.77.168.121"
        conn["sshAuthMode"] = "key"
        conn["sshLocalPort"] = port
        if conn.get("database"):
            conn["database"] = conn.get("database").strip()
            
        print(f"\n================ Testing {name} ================")
        for mode in ssl_modes:
            conn["sslMode"] = mode
            print(f"Testing {name} with sslMode='{mode}'...")
            
            # Save connection
            save_req = urllib.request.Request(f"{backend_api}/connections", method="POST")
            save_req.add_header('Content-Type', 'application/json')
            save_req.data = json.dumps(conn).encode('utf-8')
            try:
                urllib.request.urlopen(save_req)
            except Exception:
                pass
                
            test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
            test_req.add_header('Content-Type', 'application/json')
            test_req.data = json.dumps(conn).encode('utf-8')
            try:
                test_res = urllib.request.urlopen(test_req, timeout=15)
                data = json.loads(test_res.read().decode('utf-8'))
                success = data.get('success')
                print(f"  -> {mode}: success={success}, msg={data.get('message')[:80]}")
                if success:
                    print(f"🎉 FOUND WORKING SSL MODE FOR {name}: '{mode}'")
                    break
            except Exception as e:
                print(f"  -> {mode}: error={e}")
