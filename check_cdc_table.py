import requests
auth = ('default', 'click!EnergyData@202608')

q = '''
SHOW CREATE TABLE dw_erp.cdc_p001_ssi_erp_sch_erp_system_mhs_barang
FORMAT TabSeparated
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print('=== CDC Table Schema ===')
print(r.text)

q2 = '''
SHOW CREATE TABLE dw_erp.mv_ms_barang_cdc_p001_ssi_erp_sch_erp_system_mhs_barang
FORMAT TabSeparated
'''
r2 = requests.post('http://localhost:8123/', data=q2.encode('utf-8'), auth=auth)
print('=== MV Schema ===')
print(r2.text)

