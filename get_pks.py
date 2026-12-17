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

tables = ['trd_sales_order', 'trh_sales_order', 'trh_penjualan', 'trd_pelunasan_piutang']

for t in tables:
    ddl = run_ch_query(f"SHOW CREATE TABLE dw_erp.{t}")
    ob = re.search(r'ORDER BY \((.*?)\)', ddl)
    if ob:
        print(f"{t} PKs: {ob.group(1)}")
    else:
        print(f"{t} PKs: Not found")
