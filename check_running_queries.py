import requests, json
auth = ('default', 'click!EnergyData@202608')
query = '''
SELECT 
    query_id,
    user,
    client_name,
    client_hostname,
    elapsed,
    is_cancelled,
    read_rows,
    read_bytes,
    formatReadableSize(memory_usage) as mem,
    formatReadableSize(peak_memory_usage) as peak_mem,
    query
FROM system.processes
ORDER BY elapsed DESC
FORMAT JSON
'''
try:
    resp = requests.post('http://localhost:8123/', data=query.encode('utf-8'), auth=auth)
    print(resp.text)
except Exception as e:
    print('Error:', e)

