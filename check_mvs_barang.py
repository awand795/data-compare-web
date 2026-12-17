import requests
auth = ('default', 'click!EnergyData@202608')

q = '''
SELECT name, create_table_query 
FROM system.tables 
WHERE database = 'dw_erp' AND name LIKE '%ms_barang%'
FORMAT Vertical
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print(r.text)

