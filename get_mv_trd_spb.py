import subprocess
import urllib.request
import urllib.parse

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(
        f"{CH_URL}?query={urllib.parse.quote(query)}%20FORMAT%20TSV",
        method="POST"
    )
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    with urllib.request.urlopen(req) as response:
        return response.read().decode('utf-8').strip()

print(run_ch_query("SHOW CREATE TABLE dw_erp.mv_trd_spb_cdc_p003_mkn_erp_sch_erp_gudang_trd_spb"))
