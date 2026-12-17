import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== SSI Source Connector Tables ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
cfg = json.loads(out)
tables = cfg.get("table.include.list", "").split(",")
for t in sorted(tables):
    if "langganan" in t or "pegawai" in t:
        print("  SSI Source table:", t)

print("\n=== Sink Connector: sink-clickhouse-ms_langganan-1786097994524 ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/sink-clickhouse-ms_langganan-1786097994524/config")
cfg = json.loads(out)
print("  topics:", cfg.get("topics"))
print("  database:", cfg.get("clickhouse.database", cfg.get("database")))
print("  table:", cfg.get("clickhouse.table", cfg.get("table")))

print("\n=== Sink Connector: sink-clickhouse-ms_pegawai_hr-1787123493291 ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/sink-clickhouse-ms_pegawai_hr-1787123493291/config")
cfg = json.loads(out)
print("  topics:", cfg.get("topics"))
print("  database:", cfg.get("clickhouse.database", cfg.get("database")))
print("  table:", cfg.get("clickhouse.table", cfg.get("table")))
