import requests, json

res = requests.get('http://127.0.0.1:8081/api/connections').json()
for c in res:
    print(f"ID: {c.get('id')} | Name: {c.get('name')} | DB: {c.get('database')} | Schema: {c.get('schema')}")
