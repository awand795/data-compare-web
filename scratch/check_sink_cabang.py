import subprocess, json, urllib.request

remote_code = r'''import urllib.request, json, subprocess

# 1. Check all sink connectors on Kafka Connect
req = urllib.request.urlopen("http://127.0.0.1:8083/connectors")
all_conns = json.load(req)
cabang_sinks = [c for c in all_conns if 'cabang' in c]
print("=== SINK CONNECTORS MATCHING 'cabang' ===")
print(cabang_sinks)

for c in cabang_sinks:
    req2 = urllib.request.urlopen(f"http://127.0.0.1:8083/connectors/{c}/config")
    cfg2 = json.load(req2)
    print(f"\n{c} topics: {cfg2.get('topics')}")
    print(f"{c} clickhouse table: {cfg2.get('clickhouse.table.name')}")

# 2. Check if ClickHouse has Kafka Engine tables for cabang
def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("\n=== KAFKA ENGINE TABLES IN CLICKHOUSE ===")
print(run_ch("SELECT name, engine FROM system.tables WHERE database = 'dw_erp' AND engine = 'Kafka' AND name LIKE '%cabang%'"))

# 3. Check records currently in topic cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang
print("\n=== CHECK KAFKA TOPIC OFFSETS FOR cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang ===")
try:
    cmd_k = "/opt/kafka/bin/kafka-run-class.sh kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang 2>/dev/null || docker exec kafka /opt/kafka/bin/kafka-run-class.sh kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang 2>/dev/null"
    print(subprocess.check_output(cmd_k, shell=True, text=True).strip())
except Exception as e:
    print("Offset err:", e)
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
