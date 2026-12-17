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

def run_ch(q):
    res = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", q],
                         capture_output=True, text=True)
    if res.returncode != 0:
        raise Exception(f"CH Error: {res.stderr}")
    return res.stdout.strip()

print("==================================================")
print("1. TRD_PEMINDAHAN_BARANG")
print("==================================================")
# PG keys
cur.execute("SELECT no_tran, kode_barang FROM sch_erp_gudang.trd_pemindahan_barang WHERE EXTRACT(YEAR FROM input_dt) >= 2023")
pg_pem = set(cur.fetchall())

ch_pem_raw = run_ch("SELECT no_tran, kode_barang FROM dw_erp.trd_pemindahan_barang FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 FORMAT TabSeparated")
ch_pem = set(tuple(line.split('\\t')) for line in ch_pem_raw.split('\\n') if line.strip())

extra_pem = ch_pem - pg_pem
print(f"Extra in CH: {len(extra_pem)}")

cols_pem = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trd_pemindahan_barang' AND name NOT IN ('version', 'is_deleted', 'sync_dt') FORMAT TabSeparated").split('\\n')
col_str_pem = ', '.join([f'`{c}`' for c in cols_pem if c])

# Build tombstone insert
for no_tran, kode_barang in extra_pem:
    q = f\"\"\"
    INSERT INTO dw_erp.trd_pemindahan_barang ({col_str_pem}, version, is_deleted)
    SELECT {col_str_pem}, 9999999999999999, 1
    FROM dw_erp.trd_pemindahan_barang FINAL
    WHERE kode_perusahaan = 'P201' AND no_tran = '{no_tran}' AND kode_barang = '{kode_barang}' AND is_deleted = 0;
    \"\"\"
    run_ch(q)

cnt_ch_pem = run_ch("SELECT count() FROM dw_erp.v_trd_pemindahan_barang WHERE kode_perusahaan = 'P201'")
print(f"Result trd_pemindahan_barang -> PG: {len(pg_pem)}, CH: {cnt_ch_pem}")


print("\\n==================================================")
print("2. TRD_PENJUALAN")
print("==================================================")
cur.execute(\"\"\"
SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual 
FROM sch_erp_inventory.trd_penjualan 
WHERE EXTRACT(YEAR FROM tgl_ord_jl) >= 2023
\"\"\")
pg_penj = set(cur.fetchall())

ch_penj_raw = run_ch("SELECT no_ord_jl, no_proses_jl, kode_barang, kode_status_jual FROM dw_erp.trd_penjualan FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 FORMAT TabSeparated")
ch_penj = set(tuple(line.split('\\t')) for line in ch_penj_raw.split('\\n') if line.strip())

extra_penj = ch_penj - pg_penj
print(f"Extra in CH: {len(extra_penj)}")

cols_penj = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trd_penjualan' AND name NOT IN ('version', 'is_deleted', 'sync_dt') FORMAT TabSeparated").split('\\n')
col_str_penj = ', '.join([f'`{c}`' for c in cols_penj if c])

for no_ord, no_pro, kd_brg, kd_st in extra_penj:
    q = f\"\"\"
    INSERT INTO dw_erp.trd_penjualan ({col_str_penj}, version, is_deleted)
    SELECT {col_str_penj}, 9999999999999999, 1
    FROM dw_erp.trd_penjualan FINAL
    WHERE kode_perusahaan = 'P201' AND no_ord_jl = '{no_ord}' AND no_proses_jl = '{no_pro}' AND kode_barang = '{kd_brg}' AND kode_status_jual = '{kd_st}' AND is_deleted = 0;
    \"\"\"
    run_ch(q)

cnt_ch_penj = run_ch("SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201'")
print(f"Result trd_penjualan -> PG: {len(pg_penj)}, CH: {cnt_ch_penj}")


print("\\n==================================================")
print("3. TRM_HARGA_POKOK_TRAN")
print("==================================================")
cur.execute(\"\"\"
SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang 
FROM sch_erp_inventory.trm_harga_pokok_tran 
WHERE EXTRACT(YEAR FROM tgl_acc) >= 2023
\"\"\")
pg_hp = set(cur.fetchall())

ch_hp_raw = run_ch("SELECT kode_tran, no_tran, no_ref, kode_cabang, kode_barang FROM dw_erp.trm_harga_pokok_tran FINAL WHERE kode_perusahaan = 'P201' AND is_deleted = 0 FORMAT TabSeparated")
ch_hp = set(tuple(line.split('\\t')) for line in ch_hp_raw.split('\\n') if line.strip())

extra_hp = ch_hp - pg_hp
print(f"Extra in CH: {len(extra_hp)}")

cols_hp = run_ch("SELECT name FROM system.columns WHERE database='dw_erp' AND table='trm_harga_pokok_tran' AND name NOT IN ('version', 'is_deleted', 'sync_dt') FORMAT TabSeparated").split('\\n')
col_str_hp = ', '.join([f'`{c}`' for c in cols_hp if c])

for kd_tr, no_tr, no_rf, kd_cb, kd_br in extra_hp:
    q = f\"\"\"
    INSERT INTO dw_erp.trm_harga_pokok_tran ({col_str_hp}, version, is_deleted)
    SELECT {col_str_hp}, 9999999999999999, 1
    FROM dw_erp.trm_harga_pokok_tran FINAL
    WHERE kode_perusahaan = 'P201' AND kode_tran = '{kd_tr}' AND no_tran = '{no_tr}' AND no_ref = '{no_rf}' AND kode_cabang = '{kd_cb}' AND kode_barang = '{kd_br}' AND is_deleted = 0;
    \"\"\"
    run_ch(q)

cnt_ch_hp = run_ch("SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'")
print(f"Result trm_harga_pokok_tran -> PG: {len(pg_hp)}, CH: {cnt_ch_hp}")
"""

run_ssh("cat << 'EOF' > /tmp/apply_tombstones.py\n" + script + "\nEOF")
print("Script /tmp/apply_tombstones.py written to server.")
