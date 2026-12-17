import urllib.request, urllib.parse, json, time

def q(query):
    req = urllib.request.Request('http://localhost:8123/?default_format=JSON', data=query.encode('utf-8'))
    req.add_header('X-ClickHouse-User', 'darkosync')
    req.add_header('X-ClickHouse-Key', 'darkoSync9292')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

print("Truncating tables...")
res = q("SELECT database, table FROM system.tables WHERE database NOT IN ('system', 'INFORMATION_SCHEMA', 'information_schema')")
for row in res['data']:
    db = row['database']
    tb = row['table']
    if tb.startswith('.inner'): continue
    query = f"TRUNCATE TABLE {db}.{tb}"
    print(f"Executing: {query}")
    try:
        q(query)
    except Exception as e:
        # Expected to fail json decoding because response is empty
        pass

print("Tables truncated. Triggering Debezium resync...")
url = 'http://localhost:8083/connectors/source-demo_erp-shared'
req = urllib.request.Request(url)
res = urllib.request.urlopen(req)
data = json.loads(res.read())

config = data['config']
# Make absolutely sure time.precision.mode is connect
config['time.precision.mode'] = 'connect'

print("Deleting connector...")
req_del = urllib.request.Request(url, method='DELETE')
urllib.request.urlopen(req_del)

time.sleep(2)

print("Recreating connector...")
payload = {"name": "source-demo_erp-shared", "config": config}
req_post = urllib.request.Request('http://localhost:8083/connectors', data=json.dumps(payload).encode('utf-8'), method='POST')
req_post.add_header('Content-Type', 'application/json')
urllib.request.urlopen(req_post)
print("Resync triggered successfully!")
