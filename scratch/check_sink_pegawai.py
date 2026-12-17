import urllib.request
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

# 1. Check all tables and views related to ms_pegawai_hr in ClickHouse
print("=== 1. CLICKHOUSE OBJECTS FOR ms_pegawai_hr ===")
print("Tables:")
print(run_ch("SHOW TABLES FROM dw_erp LIKE '%pegawai_hr%' FORMAT TSV"))

print("\nSHOW CREATE TABLE dw_erp.ms_pegawai_hr:")
print(run_ch("SHOW CREATE TABLE dw_erp.ms_pegawai_hr FORMAT TSV"))

# 2. Check if there are Kafka Engine tables or Materialized Views
print("\nSHOW TABLES LIKE 'kafka_%pegawai%' or 'mv_%pegawai%':")
print(run_ch("SHOW TABLES FROM dw_erp LIKE '%pegawai%' FORMAT TSV"))

# 3. Check Kafka Connect Sink Connector for ms_pegawai_hr
print("\n=== 2. KAFKA CONNECT SINK CONFIG FOR ms_pegawai_hr ===")
for sc in ['sink-clickhouse-ms_pegawai_hr-1787123493291', 'sink-clickhouse-ms_pegawai_hr-1787123493292']:
    try:
        req = urllib.request.Request(f"http://127.0.0.1:8083/connectors/{sc}/config")
        with urllib.request.urlopen(req) as resp:
            cfg = json.loads(resp.read().decode('utf-8'))
            print(f"\n--- {sc} ---")
            for k, v in cfg.items():
                print(f"  {k}: {v}")
    except Exception as e:
        print(f"Error {sc}: {e}")
