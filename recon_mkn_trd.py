import psycopg2
import requests

print('Connecting to PG MKN...')
conn = psycopg2.connect('postgresql://dbadmin:MknJakarta@mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com:8832/mkndarkoerp')
cur = conn.cursor()

print('Fetching PG data...')
pg_query = '''
SELECT no_ord_jl, kode_barang, urutan_input 
FROM sch_erp_inventory.trd_penjualan 
WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023 
  AND no_ord_jl IS NOT NULL 
  AND no_proses_jl IS NOT NULL 
  AND kode_barang IS NOT NULL 
  AND kode_status_jual IS NOT NULL
'''
cur.execute(pg_query)
pg_keys = set(cur.fetchall())
print(f'PG Count: {len(pg_keys)}')

print('Fetching CH data...')
ch_query = '''
SELECT no_ord_jl, kode_barang, urutan_input
FROM dw_erp.trd_penjualan FINAL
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
            no_ord = parts[0]
            kb = parts[1]
            ur = int(parts[2]) if parts[2].isdigit() else 0
            ch_keys.add((no_ord, kb, ur))

print(f'CH Count: {len(ch_keys)}')

missing = pg_keys - ch_keys
print(f'Missing in CH: {len(missing)}')
for m in list(missing)[:100]:
    print(m)
