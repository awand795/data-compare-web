import psycopg2
import requests

print('Connecting to PG MKN...')
conn = psycopg2.connect('postgresql://dbadmin:MknJakarta@127.0.0.1:38689/mkndarkoerp')
cur = conn.cursor()

print('Fetching PG data...')
pg_query = '''
SELECT no_tran, no_fak_jl, no_packing
FROM sch_erp_gudang.trd_spb
WHERE EXTRACT(YEAR FROM input_dt) >= 2023
'''
cur.execute(pg_query)
pg_keys = set(cur.fetchall())
print(f'PG Count: {len(pg_keys)}')

print('Fetching CH data...')
ch_query = '''
SELECT no_tran, no_fak_jl, no_packing
FROM dw_erp.trd_spb FINAL
WHERE kode_perusahaan = 'P003' AND is_deleted = 0
'''
CH_URL = 'http://localhost:8123/'
CH_AUTH = ('default', 'click!EnergyData@202608')
resp = requests.post(CH_URL, data=ch_query.encode('utf-8'), auth=CH_AUTH)
ch_keys = set()
for line in resp.text.strip().split('\n'):
    if line:
        parts = line.split('\t')
        if len(parts) >= 3:
            no_tran = parts[0]
            no_fak = parts[1]
            no_packing = parts[2]
            ch_keys.add((no_tran, no_fak, no_packing))

print(f'CH Count: {len(ch_keys)}')

missing = pg_keys - ch_keys
print(f'Missing in CH: {len(missing)}')

excess = ch_keys - pg_keys
print(f'Excess in CH: {len(excess)}')
for e in list(excess):
    print(f'EXCESS: {e}')
