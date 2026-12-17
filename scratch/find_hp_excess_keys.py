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

print("Fetching PG keys for 2026-09...")
cur.execute(\"\"\"
SELECT concat_ws('||', kode_tran, no_tran, no_ref, kode_cabang, kode_barang), to_char(tgl_acc, 'YYYY-MM-DD')
FROM sch_erp_inventory.trm_harga_pokok_tran
WHERE EXTRACT(YEAR FROM tgl_acc) = 2026 AND EXTRACT(MONTH FROM tgl_acc) = 9
\"\"\")
pg_rows = {r[0]: r[1] for r in cur.fetchall()}
print(f"PG count: {len(pg_rows)}")

print("Fetching CH keys for 2026-09...")
ch_raw = run_ch(\"\"\"
SELECT concat_ws('||', kode_tran, no_tran, no_ref, kode_cabang, kode_barang), toString(toDate(tgl_acc))
FROM dw_erp.trm_harga_pokok_tran FINAL
WHERE kode_perusahaan = 'P201' AND is_deleted = 0 AND toYear(tgl_acc) = 2026 AND toMonth(tgl_acc) = 9
FORMAT TabSeparated
\"\"\")
ch_rows = {}
for line in ch_raw.splitlines():
    if '\\t' in line:
        k, dt = line.split('\\t')
        ch_rows[k] = dt

print(f"CH count: {len(ch_rows)}")

extra = set(ch_rows.keys()) - set(pg_rows.keys())
print(f"Extra in CH: {len(extra)}")
for k in sorted(extra):
    parts = k.split('||')
    print(f"EXCESS: {parts} (Date: {ch_rows[k]})")

missing = set(pg_rows.keys()) - set(ch_rows.keys())
print(f"Missing in CH: {len(missing)}")
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/find_hp_excess_keys.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/find_hp_excess_keys.py && rm -f /tmp/find_hp_excess_keys.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("ERR:", res.stderr)
