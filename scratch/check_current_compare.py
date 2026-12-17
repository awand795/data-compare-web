import subprocess

remote_code = r'''import psycopg2, subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

checks = [
    ("MS-LANGGANAN", "SELECT count(1) FROM sch_erp_system.mhs_langganan", "SELECT count() FROM v_ms_langganan WHERE kode_perusahaan = 'P201'"),
    ("TR-PENJUALAN-HEADER", "SELECT count(1) FROM sch_erp_inventory.trh_penjualan WHERE EXTRACT(YEAR FROM tgl_fak_jl) >= 2023", "SELECT count() FROM v_trh_penjualan WHERE kode_perusahaan = 'P201'"),
    ("TR-PENJUALAN-DETAIL", "SELECT count(1) FROM sch_erp_inventory.trd_penjualan WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023", "SELECT count() FROM v_trd_penjualan WHERE kode_perusahaan = 'P201'"),
    ("TRM-HARGA-POKOK-TRAN", "SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran WHERE EXTRACT(YEAR FROM tgl_acc) >= 2023", "SELECT count() FROM v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'")
]

print("=== MBI (P201) CURRENT COMPARISON ===")
for name, q_pg, q_ch in checks:
    cur.execute(q_pg)
    pg_c = cur.fetchone()[0]
    ch_c = int(run_ch(q_ch))
    diff = ch_c - pg_c
    status = "MATCH" if diff == 0 else f"DIFF ({diff:+d})"
    print(f"{name:<25}: PG={pg_c:<8} | CH={ch_c:<8} | {status}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
import sys
sys.stdout.reconfigure(encoding='utf-8')
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
