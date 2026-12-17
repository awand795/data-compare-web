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

print("=== VERIFY TARGET VIEW COUNTS (WHAT DASHBOARD COMPARES) ===")
print("v_ms_langganan (P201):", run_ch("SELECT 'MS-LANGGANAN' AS kode_data, count(1) AS total FROM dw_erp.v_ms_langganan WHERE kode_perusahaan = 'P201' FORMAT TSV"))
print("v_ms_barang (P201):", run_ch("SELECT 'MS-BARANG' AS kode_data, count(1) AS total FROM dw_erp.v_ms_barang WHERE kode_perusahaan = 'P201' FORMAT TSV"))
print("v_ms_barang (P203):", run_ch("SELECT 'MS-BARANG' AS kode_data, count(1) AS total FROM dw_erp.v_ms_barang WHERE kode_perusahaan = 'P203' FORMAT TSV"))
