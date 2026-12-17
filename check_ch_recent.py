import requests
query = "SELECT event_time, query_duration_ms, result_rows, query FROM system.query_log WHERE type = 'QueryFinish' AND query_kind = 'Select' AND event_time > now() - INTERVAL 10 MINUTE AND event_time <= now() ORDER BY event_time DESC LIMIT 10 FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
