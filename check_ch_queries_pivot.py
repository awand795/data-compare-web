import requests
query = "SELECT event_time, query_duration_ms, memory_usage, result_rows, result_bytes, query, exception FROM system.query_log WHERE event_time >= '2026-08-21 13:36:15' AND event_time <= '2026-08-21 13:36:35' ORDER BY event_time DESC LIMIT 10 FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
