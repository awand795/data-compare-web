import requests, json

conns = requests.get('http://127.0.0.1:8081/api/connections').json()
dev_pos = next((c for c in conns if c.get('id') == '1790050800000'), None)

q = """
SELECT definition FROM pg_views 
WHERE schemaname = 'sch_erp_system' AND viewname = 'view_all_notifikasi';
"""

res_view = requests.post('http://127.0.0.1:8081/api/execute-query', json={
    'connection': dev_pos,
    'query': q
})

for line in res_view.text.splitlines():
    if '"row"' in line:
        data = json.loads(line)
        print("View definition:\n", data.get('data', {}).get('definition'))
