import urllib.request
import json

backend_api = "http://localhost:5300/api"
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

for conn in connections:
    name = conn.get("name")
    if name in ["P001-SSI-ERP", "P003-MKN-ERP", "P011-BPI-ERP"]:
        print(f"\n================ Connection: {name} ================")
        print(f"ID: {conn.get('id')}")
        print(f"Host: '{conn.get('host')}'")
        print(f"Port: {conn.get('port')}")
        print(f"Database: '{conn.get('database')}'")
        print(f"Username: '{conn.get('username')}'")
        print(f"Schema: '{conn.get('schema')}'")
        print(f"Use SSH: {conn.get('useSsh')}")
        print(f"SSH Host: '{conn.get('sshHost')}'")
        print(f"SSH Port: {conn.get('sshPort')}")
        print(f"SSH User: '{conn.get('sshUser')}'")
        print(f"SSH AuthMode: '{conn.get('sshAuthMode')}'")
        print(f"SSL Mode: '{conn.get('sslMode')}'")
        key = conn.get("sshKeyFile") or ""
        print(f"SSH Key length: {len(key)}")
