import requests
query = "SELECT event_time, query_duration_ms, result_rows, exception FROM system.query_log WHERE query_duration_ms > 2000 AND type = 'QueryFinish' AND event_time > now() - INTERVAL 10 MINUTE ORDER BY event_time DESC LIMIT 1 FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
