import requests, json
auth = ('default', 'click!EnergyData@202608')

print('=== 1. CURRENT RUNNING PROCESSES (system.processes) ===')
q_proc = '''
SELECT 
    query_id,
    elapsed,
    read_rows,
    formatReadableSize(memory_usage) as mem,
    formatReadableSize(peak_memory_usage) as peak_mem,
    is_cancelled,
    substring(query, 1, 150) as query_preview
FROM system.processes
WHERE query NOT LIKE '%system.processes%'
ORDER BY elapsed DESC
FORMAT PrettyCompactMonoBlock
'''
r = requests.post('http://localhost:8123/', data=q_proc.encode('utf-8'), auth=auth)
print(r.text if r.text.strip() else 'Tidak ada query yang sedang berjalan saat ini.')

print('\n=== 2. RUNNING MUTATIONS / BACKGROUND MERGES ===')
q_mut = '''
SELECT 
    database,
    table,
    mutation_id,
    command,
    create_time,
    is_done,
    parts_to_do
FROM system.mutations
WHERE is_done = 0
FORMAT PrettyCompactMonoBlock
'''
r_mut = requests.post('http://localhost:8123/', data=q_mut.encode('utf-8'), auth=auth)
print(r_mut.text if r_mut.text.strip() else 'Tidak ada mutation/alter background yang menggantung.')

print('\n=== 3. TOP RECENT QUERIES WITH HIGHEST DURATION / MEMORY (Last 1 Hour) ===')
q_log = '''
SELECT 
    event_time,
    type,
    query_duration_ms,
    read_rows,
    formatReadableSize(memory_usage) as mem_peak,
    exception_code,
    substring(exception, 1, 80) as err_msg,
    substring(query, 1, 100) as query_preview
FROM system.query_log
WHERE event_time >= now() - INTERVAL 1 HOUR
  AND type IN ('QueryFinish', 'ExceptionWhileProcessing')
ORDER BY query_duration_ms DESC
LIMIT 10
FORMAT PrettyCompactMonoBlock
'''
r_log = requests.post('http://localhost:8123/', data=q_log.encode('utf-8'), auth=auth)
print(r_log.text)

