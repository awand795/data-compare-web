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

print("=== CHECK CABANG_HR TABLES ===")
print("cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr count:", run_ch("SELECT count(*) FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr"))
print("cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_cabang_hr count:", run_ch("SELECT count(*) FROM dw_erp.cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_cabang_hr"))

print("\nSample cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr:")
print(run_ch("SELECT * FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr LIMIT 5 FORMAT TSVWithNames"))

print("\nSample cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_cabang_hr:")
print(run_ch("SELECT * FROM dw_erp.cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_cabang_hr LIMIT 5 FORMAT TSVWithNames"))

print("\nDistinct kode_cabang_hr in cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr:")
print(run_ch("SELECT DISTINCT kode_cabang_hr FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr FORMAT TSV"))

print("\nTesting the MV query directly for P201:")
print(run_ch("""
SELECT count(*)
FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr AS x
INNER JOIN
(
    SELECT *
    FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr
    WHERE is_deleted = 0
) AS z ON x.kode_cabang_hr = z.kode_cabang_hr
WHERE x.nip IS NOT NULL
"""))

print("\nTesting LEFT JOIN instead of INNER JOIN:")
print(run_ch("""
SELECT count(*)
FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr AS x
LEFT JOIN
(
    SELECT *
    FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr
    WHERE is_deleted = 0
) AS z ON x.kode_cabang_hr = z.kode_cabang_hr
WHERE x.nip IS NOT NULL
"""))
