import requests, time
auth = ('default', 'click!EnergyData@202608')
q = '''
SELECT vphl.* FROM dw_erp.view_penjualan_history_langganan AS vphl
WHERE kode_langganan = 'EU0322'
LIMIT 0, 200
SETTINGS max_bytes_before_external_join = 2000000000, join_algorithm = 'auto,grace_hash,partial_merge,full_sorting_merge,hash'
FORMAT TabSeparated
'''
t0 = time.time()
r = requests.post('http://localhost:8123/', data=q.encode('utf-8'), auth=auth)
t1 = time.time()
print(f'Status: {r.status_code}')
print(f'Duration: {t1-t0:.2f}s')
if r.status_code == 200:
    lines = r.text.strip().split('\n')
    print(f'Success! Returned {len(lines)} rows.')
else:
    print(f'Response: {r.text[:300]}')

