import psycopg2
import urllib.request
import urllib.parse
import json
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

# 1. Check ClickHouse Views and Tables
print("=== 1. CHECK CLICKHOUSE VIEWS/TABLES ===")
print("v_ms_pegawai_hr definition:")
print(run_ch("SHOW CREATE TABLE dw_erp.v_ms_pegawai_hr FORMAT TSV"))

print("\nms_pegawai_hr count in dw_erp:")
print("raw ms_pegawai_hr:", run_ch("SELECT kode_perusahaan, count(*) FROM dw_erp.ms_pegawai_hr GROUP BY kode_perusahaan FORMAT TSV"))
print("v_ms_pegawai_hr:", run_ch("SELECT kode_perusahaan, count(*) FROM dw_erp.v_ms_pegawai_hr GROUP BY kode_perusahaan FORMAT TSV"))

# 2. Check Kafka Connect / Debezium for MBI (P201) and MPI (P203)
print("\n=== 2. KAFKA CONNECTORS ===")
try:
    req = urllib.request.Request("http://127.0.0.1:8083/connectors")
    with urllib.request.urlopen(req) as resp:
        connectors = json.loads(resp.read().decode('utf-8'))
        print("Active Connectors Count:", len(connectors))
        pegawai_connectors = [c for c in connectors if 'pegawai' in c.lower() or 'p201' in c.lower() or 'p203' in c.lower() or 'mbi' in c.lower() or 'mpi' in c.lower()]
        print("Relevant connectors:", pegawai_connectors)
        
        # Check ms_pegawai_hr connector config
        for c in connectors:
            if 'ms_pegawai_hr' in c:
                req_c = urllib.request.Request(f"http://127.0.0.1:8083/connectors/{c}/config")
                with urllib.request.urlopen(req_c) as resp_c:
                    cfg = json.loads(resp_c.read().decode('utf-8'))
                    print(f"\nConfig of {c}:")
                    print("Topics:", cfg.get('topics'))
except Exception as e:
    print("Kafka Connect error:", e)

# 3. Check MBI & MPI Postgres Source directly
print("\n=== 3. CHECK POSTGRES SOURCE CONNECTIONS ===")
# Password from base64 UG9zTWVkYW4= is PosMedan
for name, db, p_code in [('MBI', 'mbidarkopos', 'P201'), ('MPI', 'tpidarkopos', 'P203')]:
    print(f"\n--- Checking {name} ({db} - {p_code}) ---")
    try:
        pconn = psycopg2.connect(
            host='mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com',
            port=8832,
            user='dbadmin',
            password='PosMedan',
            dbname=db,
            connect_timeout=5
        )
        pcur = pconn.cursor()
        
        # Check ms_pegawai_hr in postgres
        pcur.execute("SELECT count(*) FROM sch_erp_hr.mhs_pegawai_hr")
        print(f"[{name}] sch_erp_hr.mhs_pegawai_hr count:", pcur.fetchone()[0])
        
        # Check ms_langganan in postgres
        pcur.execute("SELECT count(*) FROM sch_erp_system.mhs_langganan")
        print(f"[{name}] sch_erp_system.mhs_langganan count:", pcur.fetchone()[0])
        
        # Check ms_barang in postgres
        pcur.execute("SELECT count(*) FROM sch_erp_system.mhs_barang")
        print(f"[{name}] sch_erp_system.mhs_barang count:", pcur.fetchone()[0])
        
        pconn.close()
    except Exception as e:
        print(f"[{name}] Postgres Error: {e}")
