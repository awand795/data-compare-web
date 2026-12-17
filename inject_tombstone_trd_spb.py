import urllib.request
import urllib.parse

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(
        CH_URL,
        data=query.encode('utf-8'),
        method="POST"
    )
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    with urllib.request.urlopen(req) as response:
        return response.read().decode('utf-8').strip()

# Insert the exact same row but with version=9999999999999 and is_deleted=1
cols = run_ch_query("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trd_spb' AND name NOT IN ('version', 'is_deleted', 'sync_dt') FORMAT TSV")
col_names = cols.split('\n')
ch_col_list_str = ', '.join([f'`{c}`' for c in col_names if c])

sql = f"""
INSERT INTO dw_erp.trd_spb ({ch_col_list_str}, version, is_deleted)
SELECT {ch_col_list_str}, 9999999999999, 1
FROM dw_erp.trd_spb FINAL
WHERE kode_perusahaan = 'P003' 
  AND no_tran = 'SPB10626000186' 
  AND no_packing = 'PSD10626002300'
  AND is_deleted = 0
"""

print(sql)
run_ch_query(sql)
print("Done inserting tombstone.")
