import subprocess
import urllib.request
import urllib.parse
import re

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(
        f"{CH_URL}?query={urllib.parse.quote(query)}%20FORMAT%20TSV",
        method="POST"
    )
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    with urllib.request.urlopen(req) as response:
        return response.read().decode('utf-8').strip()

# Get columns for cdc_p003_mkn_erp_sch_erp_inventory_trh_penjualan
cols = run_ch_query("SELECT name FROM system.columns WHERE database='dw_erp' AND table='cdc_p003_mkn_erp_sch_erp_inventory_trh_penjualan' AND name NOT IN ('version', 'is_deleted')")
col_names = cols.split('\n')
col_list_str = ', '.join([f'"{c}"' for c in col_names])
ch_col_list_str = ', '.join([f'`{c}`' for c in col_names])

sql = f"""
INSERT INTO dw_erp.cdc_p003_mkn_erp_sch_erp_inventory_trh_penjualan ({ch_col_list_str}, version, is_deleted)
SELECT {ch_col_list_str}, 9999999999999, 0
FROM postgresql('mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com:8832', 'mkndarkoerp', 'sch_erp_inventory.trh_penjualan', 'dbadmin', 'MknJakarta')
WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023
  AND concat(no_ord_jl, no_proses_jl) NOT IN (
      SELECT concat(no_ord_jl, no_proses_jl)
      FROM dw_erp.cdc_p003_mkn_erp_sch_erp_inventory_trh_penjualan FINAL
      WHERE is_deleted = 0
  )
"""

print(sql)
run_ch_query(sql)
print("Done")
