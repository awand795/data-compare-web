import subprocess

remote_code = r'''import subprocess

def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("=== CREATE TABLE cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang ===")
print(run_ch("SHOW CREATE TABLE cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang FORMAT TabSeparated"))

print("\n=== CREATE TABLE mv_ms_cabang_cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang ===")
print(run_ch("SHOW CREATE TABLE mv_ms_cabang_cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang FORMAT TabSeparated"))

print("\n=== ROWS IN ms_cabang FOR P001 WITH SYNC_DT ===")
print(run_ch("SELECT kode_perusahaan, kode_cabang, sync_dt, version, is_deleted FROM ms_cabang WHERE kode_perusahaan = 'P001' FORMAT TabSeparatedWithNames"))

# Check Kafka topics on the system
try:
    topics = subprocess.check_output("/opt/kafka/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list 2>/dev/null || kafka-topics --bootstrap-server 127.0.0.1:9092 --list 2>/dev/null", shell=True, text=True).strip()
    match_topics = [t for t in topics.splitlines() if 'mhs_cabang' in t]
    print("\n=== KAFKA TOPICS WITH 'mhs_cabang' ===")
    print(match_topics)
except Exception as e:
    print("Kafka err:", e)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
