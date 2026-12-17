import requests
resp = requests.get('http://localhost:8083/connectors/sink-clickhouse-trm_penjualan_merek-1787215089355/config')
print(resp.text)
