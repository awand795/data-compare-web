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

print("=== CHECK VERSIONS IN dw_erp.trh_penjualan (P001) ===")
print("Count with version >= 100000000000000 (huge timestamp):")
print(run_ch("SELECT count(*) FROM dw_erp.trh_penjualan WHERE kode_perusahaan='P001' AND version >= 100000000000000"))

print("\nDistinct large versions in trh_penjualan:")
print(run_ch("SELECT version, count(*) FROM dw_erp.trh_penjualan WHERE kode_perusahaan='P001' AND version >= 100000000000000 GROUP BY version ORDER BY count(*) DESC LIMIT 10 FORMAT TSV"))

print("\n=== CHECK VERSIONS IN dw_erp.trd_penjualan (P001) ===")
print("Count with version >= 100000000000000:")
print(run_ch("SELECT count(*) FROM dw_erp.trd_penjualan WHERE kode_perusahaan='P001' AND version >= 100000000000000"))

print("\nDistinct large versions in trd_penjualan:")
print(run_ch("SELECT version, count(*) FROM dw_erp.trd_penjualan WHERE kode_perusahaan='P001' AND version >= 100000000000000 GROUP BY version ORDER BY count(*) DESC LIMIT 10 FORMAT TSV"))

print("\n=== CHECK WHERE DEBEZIUM GETS ITS VERSION ===")
# How does Debezium send version in Kafka?
print("Min version in trh_penjualan:", run_ch("SELECT min(version), max(version) FROM dw_erp.trh_penjualan WHERE kode_perusahaan='P001' FORMAT TSV"))
