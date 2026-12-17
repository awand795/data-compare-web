import requests, json

r = requests.get('http://localhost:8083/connectors')
sinks = r.json()
print('Total connectors:', len(sinks))
for s in sinks:
    cfg = requests.get(f'http://localhost:8083/connectors/{s}/config').json()
    topics = cfg.get('topics', '')
    if 'mhs_barang' in topics or 'ms_barang' in s:
        print(f'{s}: topics = {topics}')

