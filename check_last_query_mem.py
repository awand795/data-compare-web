import requests
auth = ('default', 'click!EnergyData@202608')
q = '''
SELECT 
    query_id,
    query_duration_ms,
    read_rows,
    formatReadableSize(memory_usage) as peak_mem,
    formatReadableSize(read_bytes) as read_bytes_formatted,
    exception_code
FROM system.query_log
WHERE type = 'QueryFinish'
ORDER BY event_time DESC
LIMIT 1
FORMAT Vertical
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print(r.text)

