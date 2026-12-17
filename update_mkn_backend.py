import urllib.request
import json

connector = "source-p003_mkn_erp-shared"

print(f"Updating {connector}...")
req = urllib.request.Request(f"http://localhost:8083/connectors/{connector}/config")
response = urllib.request.urlopen(req)
config = json.loads(response.read().decode('utf-8'))

config["database.hostname"] = "tasks.backend"
config["database.port"] = "39157"
config["database.password"] = "MknJakarta"

req_put = urllib.request.Request(f"http://localhost:8083/connectors/{connector}/config", method="PUT")
req_put.add_header('Content-Type', 'application/json')
req_put.data = json.dumps(config).encode('utf-8')

try:
    response_put = urllib.request.urlopen(req_put)
    print(f"Updated {connector}: {response_put.status}")
except urllib.error.HTTPError as e:
    print(f"Error HTTP: {e.code}")
    print(e.read().decode('utf-8'))
except Exception as e:
    print(f"Error: {e}")
