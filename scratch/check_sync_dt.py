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

print("Sample rows with version = 1790175068117000:")
print(run_ch("SELECT no_ord_jl, sync_dt, version FROM dw_erp.trh_penjualan WHERE version = 1790175068117000 LIMIT 5 FORMAT TSVWithNames"))

print("\nSample rows with normal CDC version in trh_penjualan:")
print(run_ch("SELECT no_ord_jl, sync_dt, version FROM dw_erp.trh_penjualan WHERE version < 100000000000000 LIMIT 5 FORMAT TSVWithNames"))
