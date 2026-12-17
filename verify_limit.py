import requests
auth = ('default', 'click!EnergyData@202608')
query = "SELECT metric, formatReadableSize(value) as val FROM system.asynchronous_metrics WHERE metric LIKE '%MemoryTracking%' OR metric = 'MemoryResident' FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode(), auth=auth)
print(resp.text)
