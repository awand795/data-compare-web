import requests
query = "OPTIMIZE TABLE dw_erp.trd_spb FINAL"
resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print('HTTP', resp.status_code)
