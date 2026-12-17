import urllib.request, json
req = urllib.request.Request('http://localhost:8123/?default_format=JSON', data=b"SELECT count(*) as c FROM default.cdc_demo_erp_sch_erp_inventory_trh_penjualan")
req.add_header('X-ClickHouse-User', 'darkosync')
req.add_header('X-ClickHouse-Key', 'darkoSync9292')
res = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
print("Count in trh_penjualan:", res['data'][0]['c'])
