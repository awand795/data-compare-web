import urllib.request, json

data = json.loads(urllib.request.urlopen('http://94.237.69.119:8081/api/api-builder').read().decode())
targets = ['ffb26016-6244-4fc6-bb48-cac7658297cd', '573fabe62bdb0016bf1b2853ba9cefbe', '3bd72b98-f6f2-4291-a191-f5ff81aeea4b', 'c92748b2d20466d2b515d232bc77d0c0']

for ep in data:
    if ep['id'] in targets:
        print('='*70)
        print("ID:", ep['id'])
        print("Name:", ep['name'])
        print("Method:", ep['method'], "| Path:", ep['endpointPath'])
        print("Parameters:", json.dumps(ep.get('parameters'), indent=2))
        print("SQL Query:\n", ep.get('sqlQuery'))
