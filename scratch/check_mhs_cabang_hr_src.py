import psycopg2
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

print("=== CHECK MHS_CABANG_HR IN POSTGRES SOURCE ===")
# Connect to MBI (port 35190)
conn_mbi = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur_mbi = conn_mbi.cursor()
try:
    cur_mbi.execute("SELECT count(*) FROM sch_erp_hr.mhs_cabang_hr")
    print("MBI Postgres sch_erp_hr.mhs_cabang_hr count:", cur_mbi.fetchone()[0])
    cur_mbi.execute("SELECT * FROM sch_erp_hr.mhs_cabang_hr LIMIT 5")
    for r in cur_mbi.fetchall():
        print("  MBI sample:", r)
except Exception as e:
    print("MBI Postgres error:", e)
conn_mbi.close()

# Connect to MPI (port 38270)
conn_mpi = psycopg2.connect(host='127.0.0.1', port=38270, user='dbadmin', password='PosMedan', dbname='tpidarkopos')
cur_mpi = conn_mpi.cursor()
try:
    cur_mpi.execute("SELECT count(*) FROM sch_erp_hr.mhs_cabang_hr")
    print("MPI Postgres sch_erp_hr.mhs_cabang_hr count:", cur_mpi.fetchone()[0])
    cur_mpi.execute("SELECT * FROM sch_erp_hr.mhs_cabang_hr LIMIT 5")
    for r in cur_mpi.fetchall():
        print("  MPI sample:", r)
except Exception as e:
    print("MPI Postgres error:", e)
conn_mpi.close()

print("\n=== HOW DOES P001 DO IT IN CLICKHOUSE? ===")
print("SHOW CREATE TABLE dw_erp.mv_ms_pegawai_hr_cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr:")
print(run_ch("SHOW CREATE TABLE dw_erp.mv_ms_pegawai_hr_cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr FORMAT TSV"))
