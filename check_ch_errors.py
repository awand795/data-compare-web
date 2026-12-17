import requests
query = "SELECT event_time, query_duration_ms, memory_usage, exception, query FROM system.query_log WHERE type IN ('ExceptionBeforeStart', 'ExceptionWhileProcessing') ORDER BY event_time DESC LIMIT 5 FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
