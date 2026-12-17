import urllib.request
import json

res = urllib.request.urlopen("http://localhost:5300/api/dwh/pipelines")
data = json.loads(res.read().decode('utf-8'))

print(f"Total pipelines returned by API: {len(data)}")
for p in data:
    name = p.get("name")
    if "mkn" in name or "ssi" in name or "bpi" in name:
        print(f"  Name: {name} | Type: {p.get('type')} | ConnectorState: {p.get('state')} | TaskState: {p.get('task_state')}")
