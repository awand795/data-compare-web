import requests
auth = ('default', 'click!EnergyData@202608')
q = '''
SHOW CREATE TABLE dw_erp.view_penjualan_history_langganan
FORMAT TabSeparated
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print(r.text)

