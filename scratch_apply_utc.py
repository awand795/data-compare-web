import subprocess

def run_ch(q):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", q], capture_output=True, text=True)
    return p.stdout.strip(), p.stderr.strip()

print("=== 1. ALTER trm_harga_pokok_tran to UTC ===")
out, err = run_ch("""
ALTER TABLE dw_erp.trm_harga_pokok_tran 
    MODIFY COLUMN tgl_acc Nullable(DateTime64(3, 'UTC')),
    MODIFY COLUMN tgl_input_tran Nullable(DateTime64(3, 'UTC')),
    MODIFY COLUMN input_dt Nullable(DateTime64(3, 'UTC')),
    MODIFY COLUMN update_dt Nullable(DateTime64(3, 'UTC'));
""")
print("ALTER trm_harga_pokok_tran:", out, err)

out_v, err_v = run_ch("""
CREATE OR REPLACE VIEW dw_erp.v_trm_harga_pokok_tran AS 
SELECT * FROM dw_erp.trm_harga_pokok_tran FINAL WHERE is_deleted = 0;
""")
print("REPLACE VIEW v_trm_harga_pokok_tran:", out_v, err_v)

print("\n=== 2. ALTER stp_serial_dokumen_arsip to UTC ===")
out, err = run_ch("""
ALTER TABLE dw_erp.stp_serial_dokumen_arsip 
    MODIFY COLUMN input_dt Nullable(DateTime64(3, 'UTC')),
    MODIFY COLUMN update_dt Nullable(DateTime64(3, 'UTC'));
""")
print("ALTER stp_serial_dokumen_arsip:", out, err)

out_v, err_v = run_ch("""
CREATE OR REPLACE VIEW dw_erp.v_stp_serial_dokumen_arsip AS 
SELECT * FROM dw_erp.stp_serial_dokumen_arsip FINAL WHERE is_deleted = 0;
""")
print("REPLACE VIEW v_stp_serial_dokumen_arsip:", out_v, err_v)

print("\n=== 3. ALTER trd_janji_bayar & trh_janji_bayar to UTC ===")
run_ch("""
ALTER TABLE dw_erp.trd_janji_bayar 
    MODIFY COLUMN input_dt Nullable(DateTime64(3, 'UTC')),
    MODIFY COLUMN update_dt Nullable(DateTime64(3, 'UTC'));
CREATE OR REPLACE VIEW dw_erp.v_trd_janji_bayar AS 
SELECT * FROM dw_erp.trd_janji_bayar FINAL WHERE is_deleted = 0;

ALTER TABLE dw_erp.trh_janji_bayar 
    MODIFY COLUMN input_dt Nullable(DateTime64(3, 'UTC')),
    MODIFY COLUMN update_dt Nullable(DateTime64(3, 'UTC'));
CREATE OR REPLACE VIEW dw_erp.v_trh_janji_bayar AS 
SELECT * FROM dw_erp.trh_janji_bayar FINAL WHERE is_deleted = 0;
""")

print("\n=== 4. VERIFY RESULTS ON trm_harga_pokok_tran (MO1203126003699-TRM) ===")
res, _ = run_ch("""
SELECT no_tran, input_dt, sync_dt 
FROM dw_erp.v_trm_harga_pokok_tran 
WHERE no_tran = 'MO1203126003699-TRM' 
LIMIT 1 FORMAT Vertical;
""")
print(res)

print("\n=== 5. VERIFY RESULTS ON stp_serial_dokumen_arsip ===")
res_stp, _ = run_ch("""
SELECT kode_perusahaan, kode_dokumen, no_dokumen, input_dt, sync_dt 
FROM dw_erp.v_stp_serial_dokumen_arsip 
WHERE kode_perusahaan = 'P001' 
ORDER BY input_dt DESC 
LIMIT 1 FORMAT Vertical;
""")
print(res_stp)
