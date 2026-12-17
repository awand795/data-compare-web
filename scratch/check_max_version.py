import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

tables = ['trd_pemindahan_barang', 'trd_penjualan', 'trm_harga_pokok_tran']
for t in tables:
    cmd = f"""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT max(version) FROM dw_erp.{t} WHERE kode_perusahaan = 'P201';" """
    out, _ = run_ssh(cmd)
    print(f"max(version) in {t}:", out.strip())
