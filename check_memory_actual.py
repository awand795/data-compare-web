import requests
auth = ('default', 'click!EnergyData@202608')
query = "SELECT metric, formatReadableSize(value) FROM system.asynchronous_metrics WHERE metric IN ('MemoryResident','OSMemoryAvailable','OSMemoryTotal') FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode(), auth=auth)
print(resp.text)
