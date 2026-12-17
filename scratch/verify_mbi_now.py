import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script = """
import psycopg2
import subprocess

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

def run_ch(q):
    res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", q],
                         capture_output=True, text=True)
    return res.stdout.strip()

queries = [
    ("TR-PEMINDAHAN-BARANG-HEADER",
     "SELECT count(1) FROM sch_erp_gudang.trh_pemindahan_barang x WHERE EXTRACT (YEAR FROM x.tgl_tran) >= 2023",
     "SELECT count(1) FROM dw_erp.v_trh_pemindahan_barang WHERE kode_perusahaan = 'P201'"),
    ("TR-PEMINDAHAN-BARANG-DETAIL",
     "SELECT count(1) FROM sch_erp_gudang.trd_pemindahan_barang x WHERE EXTRACT (YEAR FROM x.input_dt) >= 2023",
     "SELECT count(1) FROM dw_erp.v_trd_pemindahan_barang WHERE kode_perusahaan = 'P201'"),
    ("TR-PENJUALAN-HEADER",
     "SELECT count(1) FROM sch_erp_inventory.trh_penjualan a WHERE EXTRACT (YEAR FROM a.tgl_fak_jl) >= 2023",
     "SELECT count(1) FROM dw_erp.v_trh_penjualan WHERE kode_perusahaan = 'P201'"),
    ("TR-PENJUALAN-DETAIL",
     "SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT (YEAR FROM a.tgl_ord_jl) >= 2023",
     "SELECT count(1) FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201'"),
    ("TRM-HARGA-POKOK-TRAN",
     "SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran a WHERE EXTRACT (YEAR FROM a.tgl_acc) >= 2023",
     "SELECT count(1) FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'")
]

for name, q_pg, q_ch in queries:
    cur.execute(q_pg)
    cnt_pg = cur.fetchone()[0]
    cnt_ch = int(run_ch(q_ch))
    match = "MATCH [OK]" if cnt_pg == cnt_ch else f"DIFFERENT [ERR] (Diff: {cnt_ch - cnt_pg})"
    print(f"{name:30} | SRC: {cnt_pg:8} | TGT: {cnt_ch:8} | {match}")
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/verify_all.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/verify_all.py && rm -f /tmp/verify_all.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
