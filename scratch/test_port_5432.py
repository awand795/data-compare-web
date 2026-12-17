import urllib.request
import json

backend_api = "http://tasks.backend:8081/api"
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

for c in connections:
    if c.get("name") in ["P001-SSI-ERP", "P011-BPI-ERP"]:
        name = c.get("name")
        c["sshUser"] = "antoni"
        c["sshPort"] = 2233
        c["sshHost"] = "52.77.168.121"
        c["sshAuthMode"] = "key"
        if c.get("database"):
            c["database"] = c.get("database").strip()
            
        print(f"\nTesting {name} with port=5432...")
        c_copy = dict(c)
        c_copy["port"] = 5432
        
        test_req = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req.add_header('Content-Type', 'application/json')
        test_req.data = json.dumps(c_copy).encode('utf-8')
        try:
            test_res = urllib.request.urlopen(test_req, timeout=15)
            data = json.loads(test_res.read().decode('utf-8'))
            print(f"  -> Port 5432: success={data.get('success')}, msg={data.get('message')}")
        except Exception as e:
            print(f"  -> Port 5432 Exception: {e}")
            
        print(f"Testing {name} with port=8832...")
        c_copy2 = dict(c)
        c_copy2["port"] = 8832
        test_req2 = urllib.request.Request(f"{backend_api}/test-connection", method="POST")
        test_req2.add_header('Content-Type', 'application/json')
        test_req2.data = json.dumps(c_copy2).encode('utf-8')
        try:
            test_res2 = urllib.request.urlopen(test_req2, timeout=15)
            data2 = json.loads(test_res2.read().decode('utf-8'))
            print(f"  -> Port 8832: success={data2.get('success')}, msg={data2.get('message')}")
        except Exception as e:
            print(f"  -> Port 8832 Exception: {e}")
