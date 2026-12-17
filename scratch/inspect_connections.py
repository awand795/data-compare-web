import urllib.request
import json

backend_api = "http://tasks.backend:8081/api"
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))

for c in connections:
    name = c.get("name")
    if name in ["P001-SSI-ERP", "P003-MKN-ERP", "P011-BPI-ERP"]:
        print(f"\n--- {name} ---")
        print(f"  DB Host: {c.get('host')}:{c.get('port')} (DB: {c.get('database')}, User: {c.get('username')})")
        print(f"  Use SSH: {c.get('useSsh')}")
        print(f"  SSH Host: {c.get('sshHost')}:{c.get('sshPort')}")
        print(f"  SSH User: {c.get('sshUser')}")
        print(f"  SSH Auth Mode: {c.get('sshAuthMode')}")
        print(f"  SSH Key File: {c.get('sshKeyFile')}")
