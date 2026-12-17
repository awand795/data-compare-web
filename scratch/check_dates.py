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

print("=== CHECK DATES IN CLICKHOUSE FOR P001 ===")
print("trh_penjualan total:", run_ch("SELECT count(*) FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan='P001'"))
print("trh_penjualan >= 2023:", run_ch("SELECT count(*) FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan='P001' AND toYear(tgl_fak_jl) >= 2023"))
print("trh_penjualan < 2023 or null:", run_ch("SELECT count(*) FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan='P001' AND (toYear(tgl_fak_jl) < 2023 OR isNull(tgl_fak_jl))"))

print("\ntrd_penjualan total:", run_ch("SELECT count(*) FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan='P001'"))
print("trd_penjualan >= 2023:", run_ch("SELECT count(*) FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan='P001' AND toYear(tgl_ord_jl) >= 2023"))
print("trd_penjualan < 2023 or null:", run_ch("SELECT count(*) FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan='P001' AND (toYear(tgl_ord_jl) < 2023 OR isNull(tgl_ord_jl))"))

print("\ntrd_spb total:", run_ch("SELECT count(*) FROM dw_erp.v_trd_spb WHERE kode_perusahaan='P001'"))
print("trd_spb >= 2023:", run_ch("SELECT count(*) FROM dw_erp.v_trd_spb WHERE kode_perusahaan='P001' AND toYear(input_dt) >= 2023"))
print("trd_spb < 2023 or null:", run_ch("SELECT count(*) FROM dw_erp.v_trd_spb WHERE kode_perusahaan='P001' AND (toYear(input_dt) < 2023 OR isNull(input_dt))"))
