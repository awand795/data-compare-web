import urllib.request
import json
import time

connectors = ["source-p001_ssi_erp-shared", "source-p003_mkn_erp-shared"]

for connector in connectors:
    print(f"Updating {connector}...")
    req = urllib.request.Request(f"http://localhost:8083/connectors/{connector}/config")
    try:
        response = urllib.request.urlopen(req)
        config = json.loads(response.read().decode('utf-8'))
        
        config["database.hostname"] = "172.21.0.1"
        
        req_put = urllib.request.Request(f"http://localhost:8083/connectors/{connector}/config", method="PUT")
        req_put.add_header('Content-Type', 'application/json')
        req_put.data = json.dumps(config).encode('utf-8')
        
        response_put = urllib.request.urlopen(req_put)
        print(f"Updated {connector}: {response_put.status}")
    except Exception as e:
        print(f"Error updating {connector}: {e}")
