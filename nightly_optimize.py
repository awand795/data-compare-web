import urllib.request, base64, time

def q_ch(sql):
    req = urllib.request.Request('http://127.0.0.1:8123/?max_execution_time=0', data=sql.encode('utf-8'), method='POST')
    auth = base64.b64encode(b'default:click!EnergyData@202608').decode('ascii')
    req.add_header('Authorization', 'Basic ' + auth)
    try:
        urllib.request.urlopen(req, timeout=600)
    except Exception as e:
        print(f"Error optimizing: {e}")

print("Starting nightly OPTIMIZE TABLE...")
tables = [
    "trh_penjualan", "trd_penjualan", "trh_sales_order", "trd_sales_order",
    "trh_retur_penjualan", "trd_retur_penjualan", "trm_check_in_out_salesman",
    "trh_packing_slip", "trd_packing_slip_resi_detail", "trh_spb", "trd_spb",
    "trh_surat_jalan", "trm_harga_pokok_saldo", "trm_harga_pokok_tran",
    "trh_pemindahan_barang", "trd_pemindahan_barang", "trh_pelunasan_piutang",
    "trd_pelunasan_piutang", "trd_pelunasan_piutang_faktur", "trh_penyelesaian_titipan",
    "trd_penyelesaian_titipan", "trh_potong_retur_penjualan", "trd_potong_retur_penjualan",
    "trm_pdc_masuk", "trh_nd_penjualan", "trd_nd_penjualan", "trh_nk_penjualan", "trd_nk_penjualan"
]

for t in tables:
    print(f"Optimizing dw_erp.{t}...")
    q_ch(f"OPTIMIZE TABLE dw_erp.{t} FINAL")
    time.sleep(2) # Give it a brief pause

print("Finished nightly OPTIMIZE TABLE.")
