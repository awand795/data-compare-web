import requests
resp = requests.post('http://localhost:8123/', data="SELECT no_ord_jl, kode_barang, urutan_input FROM dw_erp.trd_penjualan FINAL WHERE no_ord_jl = 'SO10226001954'".encode('utf-8'), auth=('default', 'click!EnergyData@202608'))
print(repr(resp.text))
