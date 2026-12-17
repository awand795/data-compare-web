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

print(run_ch_query("SHOW TABLES FROM dw_erp LIKE '%kafka%'"))
print("---")
print(run_ch_query("SHOW TABLES FROM dw_erp LIKE '%consumer%'"))
