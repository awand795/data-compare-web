import json
import urllib.request
url = 'http://localhost:8083/connectors/source-demo_erp-shared'
req = urllib.request.Request(url)
res = urllib.request.urlopen(req)
data = json.loads(res.read())
config = data['config']
config['time.precision.mode'] = 'connect'
put_req = urllib.request.Request(url + '/config', data=json.dumps(config).encode('utf-8'), method='PUT')
put_req.add_header('Content-Type', 'application/json')
put_res = urllib.request.urlopen(put_req)
print('UPDATED:', put_res.read().decode('utf-8'))
