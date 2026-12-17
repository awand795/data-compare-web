import requests
resp = requests.post('http://localhost:8123/', data="SELECT no_fak_jl, is_deleted FROM dw_erp.trd_spb FINAL WHERE no_tran = 'SPB10126001257'".encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(resp.text)
