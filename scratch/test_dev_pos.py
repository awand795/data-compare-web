import requests, json

conn_id = "1790050800000" # DEV-POS
# Check schemas
url_schemas = f"http://127.0.0.1:8081/api/schemas?connectionId={conn_id}"
r = requests.get(url_schemas)
print("Schemas response:", r.status_code, r.text[:300])

# Check tables with payload
r2 = requests.get(f"http://127.0.0.1:8081/api/tables?connectionId={conn_id}")
print("Tables response:", r2.status_code, r2.text[:300])
