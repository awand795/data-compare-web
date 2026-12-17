import urllib.request
import json
import ssl

def get_connectors():
    req = urllib.request.Request("http://localhost:8083/connectors")
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode('utf-8'))

def update_connector(name):
    req = urllib.request.Request(f"http://localhost:8083/connectors/{name}/config")
    with urllib.request.urlopen(req) as response:
        config = json.loads(response.read().decode('utf-8'))
    
    changed = False
    if 'transforms.unwrap.add.fields' in config:
        if config['transforms.unwrap.add.fields'] == 'ts_ms':
            config['transforms.unwrap.add.fields'] = 'lsn'
            changed = True
    
    if 'transforms.rename.renames' in config:
        if '__ts_ms:version' in config['transforms.rename.renames']:
            config['transforms.rename.renames'] = config['transforms.rename.renames'].replace('__ts_ms:version', '__lsn:version')
            changed = True
            
    if changed:
        print(f"Updating connector {name}...")
        put_req = urllib.request.Request(
            f"http://localhost:8083/connectors/{name}/config",
            data=json.dumps(config).encode('utf-8'),
            method="PUT",
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(put_req) as put_response:
            print(f"Updated {name}: {put_response.getcode()}")
    else:
        print(f"Connector {name} does not need update.")

try:
    connectors = get_connectors()
    print(f"Found connectors: {connectors}")
    for c in connectors:
        update_connector(c)
except Exception as e:
    print(f"Error: {e}")
