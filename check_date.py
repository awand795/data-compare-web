import urllib.request, json
req = urllib.request.Request('http://localhost:8123/?default_format=JSON', data=b"SELECT * FROM default.cdc_demo_erp_sch_erp_inventory_trh_penjualan LIMIT 1")
req.add_header('X-ClickHouse-User', 'darkosync')
req.add_header('X-ClickHouse-Key', 'darkoSync9292')
res = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
print('Sample row in trh_penjualan:', res['data'][0] if res['data'] else 'Empty')
