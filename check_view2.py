import requests
auth = ('default', 'click!EnergyData@202608')
q = '''
SELECT create_table_query 
FROM system.tables 
WHERE database = 'dw_erp' AND name = 'view_penjualan_history_langganan'
FORMAT Vertical
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print(r.text[:2000])

