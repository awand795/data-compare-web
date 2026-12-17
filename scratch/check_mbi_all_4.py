import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

def run_mbi_pg(sql):
    cmd = f"""PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c "{sql}" """
    out, _ = run_ssh(cmd)
    return out.strip()

def run_ch(sql):
    cmd = f"""clickhouse-client --password 'click!EnergyData@202608' --query "{sql}" """
    out, _ = run_ssh(cmd)
    return out.strip()

print("1. TR-PEMINDAHAN-BARANG-HEADER:")
q_pg_trh_pem = "SELECT count(1) FROM sch_erp_gudang.trh_pemindahan_barang x WHERE EXTRACT(YEAR FROM x.tgl_tran) >= 2023"
q_ch_trh_pem = "SELECT count() FROM dw_erp.v_trh_pemindahan_barang WHERE kode_perusahaan = 'P201'"
q_ch_trh_pem_flt = "SELECT count() FROM dw_erp.v_trh_pemindahan_barang WHERE kode_perusahaan = 'P201' AND toYear(tgl_tran) >= 2023"
print("  PG (>=2023):", run_mbi_pg(q_pg_trh_pem))
print("  CH (total):", run_ch(q_ch_trh_pem))
print("  CH (toYear>=2023):", run_ch(q_ch_trh_pem_flt))
print("  CH (toYear<2023 or null):", run_ch("SELECT count() FROM dw_erp.v_trh_pemindahan_barang WHERE kode_perusahaan = 'P201' AND (toYear(tgl_tran) < 2023 OR isNull(tgl_tran))"))

print("\n2. TR-PEMINDAHAN-BARANG-DETAIL:")
q_pg_trd_pem = "SELECT count(1) FROM sch_erp_gudang.trd_pemindahan_barang x WHERE EXTRACT(YEAR FROM x.input_dt) >= 2023"
q_ch_trd_pem = "SELECT count() FROM dw_erp.v_trd_pemindahan_barang WHERE kode_perusahaan = 'P201'"
q_ch_trd_pem_flt = "SELECT count() FROM dw_erp.v_trd_pemindahan_barang WHERE kode_perusahaan = 'P201' AND toYear(input_dt) >= 2023"
print("  PG (>=2023):", run_mbi_pg(q_pg_trd_pem))
print("  CH (total):", run_ch(q_ch_trd_pem))
print("  CH (toYear>=2023):", run_ch(q_ch_trd_pem_flt))
print("  CH (toYear<2023 or null):", run_ch("SELECT count() FROM dw_erp.v_trd_pemindahan_barang WHERE kode_perusahaan = 'P201' AND (toYear(input_dt) < 2023 OR isNull(input_dt))"))

print("\n3. TR-PENJUALAN-DETAIL:")
q_pg_trd_penj = "SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_ord_jl) >= 2023"
q_ch_trd_penj = "SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201'"
q_ch_trd_penj_flt = "SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' AND toYear(tgl_ord_jl) >= 2023"
print("  PG (>=2023):", run_mbi_pg(q_pg_trd_penj))
print("  CH (total):", run_ch(q_ch_trd_penj))
print("  CH (toYear>=2023):", run_ch(q_ch_trd_penj_flt))
print("  CH (toYear<2023 or null):", run_ch("SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' AND (toYear(tgl_ord_jl) < 2023 OR isNull(tgl_ord_jl))"))

print("\n4. TRM-HARGA-POKOK-TRAN:")
q_pg_trm_hp = "SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran a WHERE EXTRACT(YEAR FROM a.tgl_acc) >= 2023"
q_ch_trm_hp = "SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201'"
q_ch_trm_hp_flt = "SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201' AND toYear(tgl_acc) >= 2023"
print("  PG (>=2023):", run_mbi_pg(q_pg_trm_hp))
print("  CH (total):", run_ch(q_ch_trm_hp))
print("  CH (toYear>=2023):", run_ch(q_ch_trm_hp_flt))
print("  CH (toYear<2023 or null):", run_ch("SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201' AND (toYear(tgl_acc) < 2023 OR isNull(tgl_acc))"))
