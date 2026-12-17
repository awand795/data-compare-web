import requests
resp = requests.get('http://localhost:8083/connectors/sink-clickhouse-trm_penjualan_faktur-1787152582179/config')
print(resp.text)
