import requests
auth = ('default', 'click!EnergyData@202608')
q = '''
SELECT name, value, description 
FROM system.settings 
WHERE name IN (
    'join_algorithm',
    'max_bytes_in_join',
    'join_overflow_mode',
    'default_max_bytes_in_join',
    'max_bytes_before_external_group_by',
    'max_bytes_before_external_sort',
    'grace_hash_join_initial_buckets',
    'max_bytes_in_distinct'
)
FORMAT PrettyCompactMonoBlock
'''
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
print(r.text)

