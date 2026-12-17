import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

tables = ['trd_pemindahan_barang', 'trd_penjualan', 'trm_harga_pokok_tran']
for t in tables:
    cmd = f"""clickhouse-client --password 'click!EnergyData@202608' --query "SHOW CREATE TABLE dw_erp.{t} FORMAT TabSeparated;" """
    out, _ = run_ssh(cmd)
    print(f"=== {t} ===")
    print(out.strip())
    print()
