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

print("=== SHOW CREATE cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan ===")
print(run_ch("SHOW CREATE TABLE dw_erp.cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan FORMAT TSV"))

print("\n=== ALL ROWS FOR SO00526005396 IN CDC TABLE ===")
print(run_ch("SELECT no_ord_jl, no_proses_jl, no_fak_jl, tgl_fak_jl, is_deleted, version FROM dw_erp.cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan WHERE no_ord_jl='SO00526005396' FORMAT TSVWithNames"))
