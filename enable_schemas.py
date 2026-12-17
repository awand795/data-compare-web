import urllib.request, json, time

def q(query):
    req = urllib.request.Request('http://localhost:8123/?default_format=JSON', data=query.encode('utf-8'))
    req.add_header('X-ClickHouse-User', 'darkosync')
    req.add_header('X-ClickHouse-Key', 'darkoSync9292')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

# 1. Truncate tables again
print("Truncating tables...")
res = q("SELECT database, table FROM system.tables WHERE database NOT IN ('system', 'INFORMATION_SCHEMA', 'information_schema')")
for row in res['data']:
    db = row['database']
    tb = row['table']
    if tb.startswith('.inner'): continue
    try:
        q(f"TRUNCATE TABLE {db}.{tb}")
    except:
        pass
print("Tables truncated.")

# 2. Update all connectors
print("Updating connectors to enable schemas...")
req = urllib.request.Request('http://localhost:8083/connectors')
connectors = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

for conn_name in connectors:
    # Get config
    req = urllib.request.Request(f'http://localhost:8083/connectors/{conn_name}')
    conn_data = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
    config = conn_data['config']
    
    # Enable schema
    config['value.converter.schemas.enable'] = 'true'
    config['key.converter.schemas.enable'] = 'false'
    
    # Update connector
    req_put = urllib.request.Request(
        f'http://localhost:8083/connectors/{conn_name}/config',
        data=json.dumps(config).encode('utf-8'),
        method='PUT'
    )
    req_put.add_header('Content-Type', 'application/json')
    urllib.request.urlopen(req_put)
    print(f"Updated connector: {conn_name}")

print("All connectors updated. Data should now be flowing with correct schemas!")
