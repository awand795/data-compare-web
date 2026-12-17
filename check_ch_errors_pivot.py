import requests
query = "SELECT event_time, query_duration_ms, exception, query FROM system.query_log WHERE type IN ('ExceptionBeforeStart', 'ExceptionWhileProcessing') AND event_time >= '2026-08-21 06:36:20' AND event_time <= '2026-08-21 06:36:35' ORDER BY event_time DESC LIMIT 10 FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
