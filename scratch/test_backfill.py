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

print("=== TEST BACKFILL QUERY DRY-RUN ===")
q_test_p201 = """
SELECT count(*)
FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_pegawai_hr AS x
CROSS JOIN (SELECT 'P201' AS kode_perusahaan) AS y
LEFT JOIN (
    SELECT * FROM dw_erp.cdc_p201_mbi_erp_pos_sch_erp_hr_mhs_cabang_hr WHERE is_deleted = 0
) AS z ON x.kode_cabang_hr = z.kode_cabang_hr
WHERE x.nip IS NOT NULL
"""
print("P201 with LEFT JOIN count:", run_ch(q_test_p201))

q_test_p203 = """
SELECT count(*)
FROM dw_erp.cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_pegawai_hr AS x
CROSS JOIN (SELECT 'P203' AS kode_perusahaan) AS y
LEFT JOIN (
    SELECT * FROM dw_erp.cdc_p203_mpi_erp_pos_sch_erp_hr_mhs_cabang_hr WHERE is_deleted = 0
) AS z ON x.kode_cabang_hr = z.kode_cabang_hr
WHERE x.nip IS NOT NULL
"""
print("P203 with LEFT JOIN count:", run_ch(q_test_p203))

# Check columns of ms_pegawai_hr
print("\nColumns of ms_pegawai_hr:")
print(run_ch("DESCRIBE TABLE dw_erp.ms_pegawai_hr FORMAT TSV"))
