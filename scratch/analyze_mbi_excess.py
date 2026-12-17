import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('UG9zTWVkYW4=').decode('utf-8')

print("==================================================")
print("=== 1. TR-PEMINDAHAN-BARANG-DETAIL ===")
print("==================================================")
# PG with filter
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_gudang.trd_pemindahan_barang x WHERE EXTRACT (YEAR FROM x.input_dt) >= 2023;
" """
out_pg1, _ = run_ssh(cmd)
# PG total
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_gudang.trd_pemindahan_barang x;
" """
out_pg1_tot, _ = run_ssh(cmd)
# CH total
out_ch1, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trd_pemindahan_barang WHERE kode_perusahaan = 'P201';" """)
# CH with filter
out_ch1_flt, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trd_pemindahan_barang WHERE kode_perusahaan = 'P201' AND toYear(input_dt) >= 2023;" """)
print(f"PG filtered: {out_pg1.strip()} | PG total: {out_pg1_tot.strip()} | CH total: {out_ch1.strip()} | CH filtered: {out_ch1_flt.strip()}")


print("\n==================================================")
print("=== 2. TR-PEMINDAHAN-BARANG-HEADER ===")
print("==================================================")
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_gudang.trh_pemindahan_barang x WHERE EXTRACT (YEAR FROM x.tgl_tran) >= 2023;
" """
out_pg2, _ = run_ssh(cmd)
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_gudang.trh_pemindahan_barang x;
" """
out_pg2_tot, _ = run_ssh(cmd)
out_ch2, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trh_pemindahan_barang WHERE kode_perusahaan = 'P201';" """)
out_ch2_flt, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trh_pemindahan_barang WHERE kode_perusahaan = 'P201' AND toYear(tgl_tran) >= 2023;" """)
print(f"PG filtered: {out_pg2.strip()} | PG total: {out_pg2_tot.strip()} | CH total: {out_ch2.strip()} | CH filtered: {out_ch2_flt.strip()}")


print("\n==================================================")
print("=== 3. TR-PENJUALAN-DETAIL ===")
print("==================================================")
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT (YEAR FROM a.tgl_ord_jl) >= 2023;
" """
out_pg3, _ = run_ssh(cmd)
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_inventory.trd_penjualan a;
" """
out_pg3_tot, _ = run_ssh(cmd)
out_ch3, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201';" """)
out_ch3_flt, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' AND toYear(tgl_ord_jl) >= 2023;" """)
print(f"PG filtered: {out_pg3.strip()} | PG total: {out_pg3_tot.strip()} | CH total: {out_ch3.strip()} | CH filtered: {out_ch3_flt.strip()}")


print("\n==================================================")
print("=== 4. TRM-HARGA-POKOK-TRAN ===")
print("==================================================")
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran a WHERE EXTRACT (YEAR FROM a.tgl_acc) >= 2023;
" """
out_pg4, _ = run_ssh(cmd)
cmd = f"""PGPASSWORD='{raw_pw}' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "
SELECT count(1) FROM sch_erp_inventory.trm_harga_pokok_tran a;
" """
out_pg4_tot, _ = run_ssh(cmd)
out_ch4, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201';" """)
out_ch4_flt, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_trm_harga_pokok_tran WHERE kode_perusahaan = 'P201' AND toYear(tgl_acc) >= 2023;" """)
print(f"PG filtered: {out_pg4.strip()} | PG total: {out_pg4_tot.strip()} | CH total: {out_ch4.strip()} | CH filtered: {out_ch4_flt.strip()}")
