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

# Target table columns
cols = run_ch_query("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trh_penjualan' AND name NOT IN ('version', 'is_deleted', 'sync_dt') FORMAT TSV")
col_names = cols.split('\n')
ch_col_list_str = ', '.join([f'`{c}`' for c in col_names if c])

# For Postgres query, we need to select these same columns. But wait, `kode_perusahaan` does not exist in Postgres!
# So we map `kode_perusahaan` to `'P003'`.
pg_col_list = []
for c in col_names:
    if not c: continue
    if c == 'kode_perusahaan':
        pg_col_list.append("'P003'")
    else:
        pg_col_list.append(f"`{c}`")
pg_col_list_str = ', '.join(pg_col_list)

sql = f"""
INSERT INTO dw_erp.trh_penjualan ({ch_col_list_str}, version, is_deleted)
SELECT {pg_col_list_str}, 9999999999999, 0
FROM postgresql('mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com:8832', 'mkndarkoerp', 'trh_penjualan', 'dbadmin', 'MknJakarta', 'sch_erp_inventory')
WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023
  AND concat(no_ord_jl, no_proses_jl) NOT IN (
      SELECT concat(no_ord_jl, no_proses_jl)
      FROM dw_erp.trh_penjualan FINAL
      WHERE is_deleted = 0 AND kode_perusahaan = 'P003'
  )
"""

print(sql)
run_ch_query(sql)
print("Done")
