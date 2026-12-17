import requests
print(requests.post('http://localhost:8123/', data='SELECT now(), timezone()'.encode('utf-8'), auth=('default', 'click!EnergyData@202608')).text)
