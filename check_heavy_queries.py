import requests
query = "SELECT event_time, query_duration_ms, memory_usage FROM system.query_log WHERE type = 'QueryFinish' AND memory_usage > 500000000 ORDER BY event_time DESC LIMIT 10 FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
