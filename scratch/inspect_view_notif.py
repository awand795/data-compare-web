import requests, json

conns = requests.get('http://127.0.0.1:8081/api/connections').json()
dev_pos = next((c for c in conns if c.get('id') == '1790050800000'), None)

dev_pos['schema'] = 'sch_erp_system'

res_cols = requests.post('http://127.0.0.1:8081/api/columns', json={
    'connection': dev_pos,
    'tableName': 'view_all_notifikasi'
}).json()
print("Columns of view_all_notifikasi:")
print(json.dumps(res_cols, indent=2))

# Execute query to see sample rows and schedule values
res_query = requests.post('http://127.0.0.1:8081/api/execute-query', json={
    'connection': dev_pos,
    'query': 'SELECT * FROM sch_erp_system.view_all_notifikasi LIMIT 5'
})

print("\nSample query response status:", res_query.status_code)
lines = [l for l in res_query.text.splitlines() if l.strip()]
for line in lines[:10]:
    print("Row:", line[:300])

# Also check distinct schedule values in view_all_notifikasi
res_sched = requests.post('http://127.0.0.1:8081/api/execute-query', json={
    'connection': dev_pos,
    'query': 'SELECT schedule, count(*) as cnt FROM sch_erp_system.view_all_notifikasi GROUP BY schedule'
})
print("\nDistinct schedules in view_all_notifikasi:")
for line in res_sched.text.splitlines():
    if line.strip():
        print(line)
