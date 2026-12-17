import subprocess

script = """
import psycopg2

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

no_trans = ['MPG14G0126005428', 'MPG14G0126005440', 'MPG14G0126005493']
for nt in no_trans:
    cur.execute(f"SELECT count(*) FROM sch_erp_inventory.trm_harga_pokok_tran WHERE no_tran = '{nt}'")
    print(f"{nt} count in PG: {cur.fetchone()[0]}")
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/check_pg_trans.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/check_pg_trans.py && rm -f /tmp/check_pg_trans.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
