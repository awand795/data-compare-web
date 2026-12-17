import requests
auth = ('default', 'click!EnergyData@202608')
q = '''
SELECT 
    query_id,
    event_time,
    query_duration_ms,
    read_rows,
    formatReadableSize(memory_usage) as mem,
    exception,
    query
FROM system.query_log
WHERE event_time >= now() - INTERVAL 30 MINUTE
  AND exception_code != 0
ORDER BY event_time DESC
LIMIT 3
FORMAT Vertical
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print(r.text)

