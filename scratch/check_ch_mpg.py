import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print(run_ch("SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang, is_deleted, version FROM dw_erp.trm_harga_pokok_tran WHERE kode_perusahaan = 'P201' AND no_tran = 'MPG14G0126005440' AND kode_barang = '16700K46N02' FORMAT TabSeparatedWithNames"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
