import subprocess, json, urllib.request

remote_code = r'''import urllib.request, json, psycopg2, subprocess

print("=== 1. CHECK DEBEZIUM SOURCE CONNECTOR ===")
req = urllib.request.urlopen("http://127.0.0.1:8083/connectors/source-p201_mbi_erp_pos-shared/config")
cfg = json.load(req)
tbls = cfg.get("table.include.list", "").split(",")
has_hp = "sch_erp_inventory.trm_harga_pokok_tran" in tbls
print("Connector: source-p201_mbi_erp_pos-shared")
print("Is sch_erp_inventory.trm_harga_pokok_tran in table.include.list?", has_hp)

print("\n=== 2. CHECK POSTGRESQL PUBLICATION ===")
conn = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
cur = conn.cursor()
cur.execute("""
SELECT pubname, tablename, schemaname 
FROM pg_publication_tables 
WHERE pubname = 'pub_slot_p201_mbi_erp_pos_shared' AND tablename = 'trm_harga_pokok_tran';
""")
print("Publication records:", cur.fetchall())

print("\n=== 3. CHECK KAFKA TOPIC ===")
try:
    cmd_k = "/opt/kafka/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list 2>/dev/null || kafka-topics --bootstrap-server 127.0.0.1:9092 --list 2>/dev/null"
    all_topics = subprocess.check_output(cmd_k, shell=True, text=True).splitlines()
    hp_topics = [t for t in all_topics if 'trm_harga_pokok_tran' in t and 'p201' in t]
    print("Matching Kafka topics for MBI trm_harga_pokok_tran:", hp_topics)
except Exception as e:
    print("Kafka err:", e)

print("\n=== 4. CHECK CLICKHOUSE SINK CONNECTOR ===")
req_s = urllib.request.urlopen("http://127.0.0.1:8083/connectors")
all_sinks = json.load(req_s)
hp_sinks = [s for s in all_sinks if 'harga_pokok' in s]
print("Matching sink connectors:", hp_sinks)
for s in hp_sinks:
    req_sc = urllib.request.urlopen(f"http://127.0.0.1:8083/connectors/{s}/config")
    sc_cfg = json.load(req_sc)
    s_topics = sc_cfg.get("topics", "").split(",")
    has_topic = any('p201' in t and 'trm_harga_pokok_tran' in t for t in s_topics)
    print(f"Sink {s} listens to MBI topic? {has_topic}")

print("\n=== 5. CHECK CLICKHOUSE TABLE & MV ===")
def run_ch(q):
    cmd = f"clickhouse-client --password 'click!EnergyData@202608' --database dw_erp --query \"{q}\""
    return subprocess.check_output(cmd, shell=True, text=True).strip()

print("Raw table exists?", run_ch("EXISTS TABLE dw_erp.cdc_p201_mbi_erp_pos_sch_erp_inventory_trm_harga_pokok_tran"))
print("MV exists?", run_ch("EXISTS TABLE dw_erp.mv_trm_harga_pokok_tran_cdc_p201_mbi_erp_pos_sch_erp_inventory_trm_harga_pokok_tran"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
import sys
sys.stdout.reconfigure(encoding='utf-8')
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
