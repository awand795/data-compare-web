import urllib.request
import base64

CH_URL = 'http://127.0.0.1:8123/'
CH_AUTH = "Basic " + base64.b64encode(b"default:click!EnergyData@202608").decode("utf-8")

def run_ch(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", CH_AUTH)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.read().decode('utf-8').strip()
    except Exception as e:
        return f"CH ERROR: {e}"

print("=== 1. COUNTS IN RAW CDC TABLES ===")
print("cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr count:", run_ch("SELECT count(*) FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr"))
print("cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_pegawai_hr count:", run_ch("SELECT count(*) FROM dw_erp.cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_pegawai_hr"))

print("\n=== 2. SHOW CREATE MATERIALIZED VIEWS ===")
print("--- mv_ms_pegawai_hr_cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr ---")
print(run_ch("SHOW CREATE TABLE dw_erp.mv_ms_pegawai_hr_cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr FORMAT TSV"))

print("\n--- mv_ms_pegawai_hr_cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_pegawai_hr ---")
print(run_ch("SHOW CREATE TABLE dw_erp.mv_ms_pegawai_hr_cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_pegawai_hr FORMAT TSV"))

print("\n=== 3. CHECK A FEW ROWS FROM RAW CDC TABLES IF ANY ===")
print("P201 sample:")
print(run_ch("SELECT * FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr LIMIT 2 FORMAT Vertical"))
print("P203 sample:")
print(run_ch("SELECT * FROM dw_erp.cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_pegawai_hr LIMIT 2 FORMAT Vertical"))
