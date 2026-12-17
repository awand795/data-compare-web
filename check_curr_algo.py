import requests
auth = ('default', 'click!EnergyData@202608')
q = '''
SELECT name, value FROM system.settings WHERE name LIKE '%join%' FORMAT PrettyCompactMonoBlock
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print(r.text)

