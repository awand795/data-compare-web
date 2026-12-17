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

print("=== CHECKING trd_penjualan ===")
# ORDER BY (kode_perusahaan, no_ord_jl, no_proses_jl, kode_barang, kode_status_jual)
cur.execute(\"\"\"
SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual 
FROM sch_erp_inventory.trd_penjualan 
WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023
\"\"\")
pg_penj = set(cur.fetchall())
print("PG trd_penjualan count:", len(pg_penj))

res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", 
                      "SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM dw_erp.trd_penjualan FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 FORMAT TabSeparated"],
                     capture_output=True, text=True)
ch_penj = set(tuple(line.split('\\t')) for line in res.stdout.strip().split('\\n') if line.strip())
print("CH trd_penjualan count:", len(ch_penj))

extra_penj = ch_penj - pg_penj
print("EXACT EXTRA IN CH trd_penjualan:", len(extra_penj))
no_ords = set(k[0] for k in extra_penj)
print("Distinct no_ord_jl in extra:", no_ords)
for no_ord in no_ords:
    cur.execute("SELECT no_ord_jl FROM sch_erp_inventory.trh_penjualan WHERE no_ord_jl = %s", (no_ord,))
    h = cur.fetchall()
    cur.execute("SELECT no_ord_jl, kode_barang FROM sch_erp_inventory.trd_penjualan WHERE no_ord_jl = %s", (no_ord,))
    d = cur.fetchall()
    print(f"no_ord_jl: {no_ord} -> Header in PG? {len(h)>0}, Items in PG: {len(d)}, Extra in CH: {[k[2] for k in extra_penj if k[0]==no_ord]}")


print("\\n=== CHECKING trm_harga_pokok_tran ===")
# ORDER BY (kode_perusahaan, kode_tran, no_tran, no_ref, kode_cabang, kode_barang)
cur.execute(\"\"\"
SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang 
FROM sch_erp_inventory.trm_harga_pokok_tran 
WHERE EXTRACT(YEAR FROM tgl_acc) >= 2023
\"\"\")
pg_hp = set(cur.fetchall())
print("PG trm_harga_pokok_tran count:", len(pg_hp))

res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", 
                      "SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang FROM dw_erp.trm_harga_pokok_tran FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 FORMAT TabSeparated"],
                     capture_output=True, text=True)
ch_hp = set(tuple(line.split('\\t')) for line in res.stdout.strip().split('\\n') if line.strip())
print("CH trm_harga_pokok_tran count:", len(ch_hp))

extra_hp = ch_hp - pg_hp
print("EXACT EXTRA IN CH trm_harga_pokok_tran:", len(extra_hp))
no_trans_hp = set(k[1] for k in extra_hp)
print("Distinct no_tran in extra trm_harga_pokok_tran (sample 10):", list(no_trans_hp)[:10])
for nt in list(no_trans_hp)[:5]:
    cur.execute("SELECT count(*) FROM sch_erp_inventory.trm_harga_pokok_tran WHERE no_tran = %s", (nt,))
    c = cur.fetchone()[0]
    print(f"no_tran: {nt} in PG: {c} rows, extra in CH: {len([k for k in extra_hp if k[1]==nt])}")
"""

run_ssh("cat << 'EOF' > /tmp/inspect_extra_others.py\n" + script + "\nEOF")
out, err = run_ssh("python3 /tmp/inspect_extra_others.py")
print(out)
if err: print("Err:", err)
