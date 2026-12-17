import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script = """
import psycopg2
import subprocess

conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()

# Get all 45 extra in CH
cur.execute("SELECT no_tran, kode_barang FROM sch_erp_gudang.trd_pemindahan_barang WHERE EXTRACT(YEAR FROM input_dt) >= 2023")
pg_keys = set(cur.fetchall())

res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", 
                      "SELECT no_tran, kode_barang FROM dw_erp.trd_pemindahan_barang FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 FORMAT TabSeparated"],
                     capture_output=True, text=True)
ch_keys = set(tuple(line.split('\\t')) for line in res.stdout.strip().split('\\n') if line.strip())

extra = ch_keys - pg_keys
print("Total extra rows in CH:", len(extra))

no_trans = set(k[0] for k in extra)
print("Distinct no_tran among extra:", no_trans)

for nt in no_trans:
    cur.execute("SELECT no_tran, tgl_tran FROM sch_erp_gudang.trh_pemindahan_barang WHERE no_tran = %s", (nt,))
    h = cur.fetchall()
    cur.execute("SELECT no_tran, kode_barang FROM sch_erp_gudang.trd_pemindahan_barang WHERE no_tran = %s", (nt,))
    d = cur.fetchall()
    print(f"no_tran: {nt} -> Header exists in PG? {len(h)>0}, Items in PG: {len(d)}, Extra items in CH: {[k[1] for k in extra if k[0]==nt]}")
"""

run_ssh("cat << 'EOF' > /tmp/inspect_extra_pem.py\n" + script + "\nEOF")
out, err = run_ssh("python3 /tmp/inspect_extra_pem.py")
print(out)
