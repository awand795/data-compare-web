import psycopg2
import subprocess
import json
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

print("=== 1. CHECK KAFKA TOPICS VIA KAFKA CLI ===")
# List topics matching pegawai
try:
    out = subprocess.check_output(
        "docker exec -i $(docker ps -q -f name=kafka | head -n 1) /opt/kafka/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list 2>/dev/null || /usr/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list 2>/dev/null || true",
        shell=True
    ).decode('utf-8')
    topics = [t for t in out.split() if 'pegawai' in t]
    print("Pegawai topics found:")
    for t in topics:
        print("  ", t)
except Exception as e:
    print("Kafka CLI error:", e)

print("\n=== 2. QUERY MBI VIA TUNNEL (PORT 35190) ===")
try:
    conn_mbi = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
    cur = conn_mbi.cursor()
    cur.execute("SELECT count(*) FROM sch_erp_hr.mhs_pegawai_hr")
    print("MBI sch_erp_hr.mhs_pegawai_hr count:", cur.fetchone()[0])
    cur.execute("SELECT count(*) FROM sch_erp_system.mhs_langganan")
    print("MBI sch_erp_system.mhs_langganan count:", cur.fetchone()[0])
    cur.execute("SELECT count(*) FROM sch_erp_system.mhs_barang")
    print("MBI sch_erp_system.mhs_barang count:", cur.fetchone()[0])
    conn_mbi.close()
except Exception as e:
    print("MBI tunnel error:", e)

print("\n=== 3. QUERY MPI VIA TUNNEL (PORT 38270) ===")
try:
    conn_mpi = psycopg2.connect(host='127.0.0.1', port=38270, user='dbadmin', password='PosMedan', dbname='tpidarkopos')
    cur = conn_mpi.cursor()
    cur.execute("SELECT count(*) FROM sch_erp_hr.mhs_pegawai_hr")
    print("MPI sch_erp_hr.mhs_pegawai_hr count:", cur.fetchone()[0])
    cur.execute("SELECT count(*) FROM sch_erp_system.mhs_langganan")
    print("MPI sch_erp_system.mhs_langganan count:", cur.fetchone()[0])
    cur.execute("SELECT count(*) FROM sch_erp_system.mhs_barang")
    print("MPI sch_erp_system.mhs_barang count:", cur.fetchone()[0])
    conn_mpi.close()
except Exception as e:
    print("MPI tunnel error:", e)

print("\n=== 4. CLICKHOUSE TABLE COUNTS ===")
print("dw_erp.ms_langganan counts by kode_perusahaan:")
print(run_ch("SELECT kode_perusahaan, count(*) FROM dw_erp.ms_langganan FINAL WHERE is_deleted=0 GROUP BY kode_perusahaan FORMAT TSV"))

print("dw_erp.ms_barang counts by kode_perusahaan:")
print(run_ch("SELECT kode_perusahaan, count(*) FROM dw_erp.ms_barang FINAL WHERE is_deleted=0 GROUP BY kode_perusahaan FORMAT TSV"))

print("dw_erp.ms_pegawai_hr counts by kode_perusahaan:")
print(run_ch("SELECT kode_perusahaan, count(*) FROM dw_erp.ms_pegawai_hr FINAL WHERE is_deleted=0 GROUP BY kode_perusahaan FORMAT TSV"))
