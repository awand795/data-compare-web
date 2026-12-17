import urllib.request, json, time

print("Fetching existing source connector config...")
req = urllib.request.Request('http://localhost:8083/connectors/source-demo_erp-shared')
try:
    conn_data = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
    config = conn_data['config']
except Exception as e:
    print("Connector already deleted or not found.")
    config = None

if not config:
    # Try fetching v2 if we already did this
    req = urllib.request.Request('http://localhost:8083/connectors/source-demo_erp-shared-v2')
    conn_data = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
    config = conn_data['config']

# Delete old connector
print("Deleting old connector...")
try:
    req_del = urllib.request.Request('http://localhost:8083/connectors/source-demo_erp-shared', method='DELETE')
    urllib.request.urlopen(req_del)
except:
    pass
try:
    req_del = urllib.request.Request('http://localhost:8083/connectors/source-demo_erp-shared-v2', method='DELETE')
    urllib.request.urlopen(req_del)
except:
    pass

time.sleep(3)

# Modify config for fresh snapshot
config['topic.prefix'] = 'source-demo_erp-shared-v2'
config['database.server.name'] = 'source-demo_erp-shared-v2'
config['slot.name'] = 'slot_demo_erp_shared_v2'
config['publication.name'] = 'pub_slot_demo_erp_shared_v2'
config['snapshot.mode'] = 'always'
config['value.converter.schemas.enable'] = 'true'
config['key.converter.schemas.enable'] = 'false'
if 'name' in config:
    del config['name']

# Post new connector
print("Recreating connector as v2 to force snapshot...")
payload = {"name": "source-demo_erp-shared-v2", "config": config}
req_post = urllib.request.Request(
    'http://localhost:8083/connectors',
    data=json.dumps(payload).encode('utf-8'),
    method='POST'
)
req_post.add_header('Content-Type', 'application/json')
urllib.request.urlopen(req_post)

print("Forced snapshot triggered successfully! Wait a few minutes for data to populate.")
