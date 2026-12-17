import urllib.request
import base64

CH_URL = 'http://127.0.0.1:8123/'
CH_AUTH = "Basic " + base64.b64encode(b"default:click!EnergyData@202608").decode("utf-8")

def run_ch(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", CH_AUTH)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.read().decode('utf-8').strip()
    except Exception as e:
        return f"CH ERROR: {e}"

print("=== ALL TABLES IN dw_erp CONTAINING 'mhs_barang' ===")
for t in run_ch("SHOW TABLES FROM dw_erp LIKE '%mhs_barang%' FORMAT TSV").split('\n'):
    print(" ", t)

print("\n=== SHOW CREATE FOR ANY MV FEEDING dw_erp.ms_barang ===")
for t in run_ch("SELECT name FROM system.tables WHERE database='dw_erp' AND engine='MaterializedView' AND create_table_query LIKE '%TO dw_erp.ms_barang\\n%' OR (engine='MaterializedView' AND create_table_query LIKE '%TO dw_erp.ms_barang %') FORMAT TSV").split('\n'):
    if t:
        print(f"\n--- {t} ---")
        print(run_ch(f"SHOW CREATE TABLE dw_erp.{t} FORMAT TSV"))
