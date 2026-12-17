import requests
auth = ('default', 'click!EnergyData@202608')
query = "SELECT name, value FROM system.server_settings WHERE name IN ('max_server_memory_usage') FORMAT TabSeparated"
resp = requests.post('http://localhost:8123/', data=query.encode(), auth=auth)
print('--- Server Settings ---')
print(resp.text)
query2 = "SELECT name, value FROM system.settings WHERE name IN ('max_threads','max_memory_usage','max_bytes_before_external_group_by','max_bytes_before_external_sort') FORMAT TabSeparated"
resp2 = requests.post('http://localhost:8123/', data=query2.encode(), auth=auth)
print('--- User Profile Settings ---')
print(resp2.text)
