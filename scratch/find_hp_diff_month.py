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

for m in range(1, 13):
    cur.execute(f"SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran WHERE EXTRACT(YEAR FROM tgl_acc) = 2026 AND EXTRACT(MONTH FROM tgl_acc) = {m}")
    pg_c = cur.fetchone()[0]
    ch_c = int(run_ch(f"SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201' AND toYear(tgl_acc) = 2026 AND toMonth(tgl_acc) = {m}"))
    diff = ch_c - pg_c
    if pg_c > 0 or ch_c > 0:
        print(f"2026-{m:02d} -> PG: {pg_c}, CH: {ch_c}, Diff: {diff}")
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/find_hp_diff_month.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/find_hp_diff_month.py && rm -f /tmp/find_hp_diff_month.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("ERR:", res.stderr)
