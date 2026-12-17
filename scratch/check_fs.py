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

print("=== CHECK FS00526004272 IN CLICKHOUSE ===")
print(run_ch("SELECT kode_perusahaan, no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl, is_deleted, version FROM dw_erp.trh_penjualan FINAL WHERE no_proses_jl='FS00526004272' FORMAT TSVWithNames"))
print(run_ch("SELECT kode_perusahaan, no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl, is_deleted, version FROM dw_erp.trh_penjualan WHERE no_proses_jl='FS00526004272' FORMAT TSVWithNames"))
