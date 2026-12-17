import requests
auth = ('default', 'click!EnergyData@202608')
query = "SELECT formatReadableSize(max_server_memory_usage) as max_ram FROM system.asynchronous_metrics WHERE metric = 'CGroupMemoryUsed' LIMIT 1 FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode(), auth=auth)
print('CGroup:', resp.text)
query2 = "SELECT name, value FROM system.server_settings WHERE name = 'max_server_memory_usage' FORMAT TabSeparated"
resp2 = requests.post('http://localhost:8123/', data=query2.encode(), auth=auth)
print('Server setting raw:', resp2.text)
