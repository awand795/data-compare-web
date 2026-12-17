import subprocess

script = """
import psycopg2
import subprocess

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

def run_ch(q):
    res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", q],
                         capture_output=True, text=True)
    return res.stdout.strip()

cur.execute("SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran a WHERE EXTRACT(YEAR FROM a.tgl_acc) >= 2023;")
cnt_pg = cur.fetchone()[0]
cnt_ch = run_ch("SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'")

print(f"TRM-HARGA-POKOK-TRAN -> PG: {cnt_pg}, CH: {cnt_ch}, Diff: {int(cnt_ch) - cnt_pg}")
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/check_hp.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/check_hp.py && rm -f /tmp/check_hp.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("ERR:", res.stderr)
