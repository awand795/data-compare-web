import urllib.request
import json

res = urllib.request.urlopen("http://localhost:5300/api/connections")
conns = json.loads(res.read().decode('utf-8'))

for c in conns:
    name = c.get("name")
    if "SSI" in name or "BPI" in name or "MKN" in name:
        print(f"\n--- Testing Connection: {name} ---")
        print(f"Host: {c.get('host')}:{c.get('port')} | DB: {c.get('database')} | User: {c.get('username')}")
        print(f"SSH: {c.get('sshUser')}@{c.get('sshHost')}:{c.get('sshPort')} | LocalPort: {c.get('sshLocalPort')}")
        
        req = urllib.request.Request("http://localhost:5300/api/test-connection", method="POST")
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps(c).encode('utf-8')
        try:
            r = urllib.request.urlopen(req, timeout=10)
            res_data = json.loads(r.read().decode('utf-8'))
            print(f"Result: success={res_data.get('success')}, message={res_data.get('message')}")
        except Exception as e:
            print(f"Error testing connection: {e}")
