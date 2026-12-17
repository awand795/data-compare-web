import requests
query = "SELECT name, value FROM system.server_settings WHERE name = 'max_server_memory_usage' FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
