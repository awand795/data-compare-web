import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== 1. Check Source Connector Config: source-p001_ssi_erp-shared ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
ssi_src_cfg = json.loads(out)
table_include = ssi_src_cfg.get("table.include.list", "")
print("table.include.list contains:")
for t in sorted(table_include.split(",")):
    if "langganan" in t or "pegawai" in t:
        print("  -", t)

print("\n=== 2. Check Sink Connector Config: sink-clickhouse-ms_langganan-1786097994524 ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/sink-clickhouse-ms_langganan-1786097994524/config")
sink_lgn_cfg = json.loads(out)
print("topics:", sink_lgn_cfg.get("topics"))
print("database:", sink_lgn_cfg.get("clickhouse.database"))
print("table:", sink_lgn_cfg.get("clickhouse.table"))

print("\n=== 3. Check Sink Connector Config: sink-clickhouse-ms_pegawai_hr-1787123493291 ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/sink-clickhouse-ms_pegawai_hr-1787123493291/config")
sink_pgw_cfg = json.loads(out)
print("topics:", sink_pgw_cfg.get("topics"))
print("database:", sink_pgw_cfg.get("clickhouse.database"))
print("table:", sink_pgw_cfg.get("clickhouse.table"))

print("\n=== 4. ClickHouse View & Table Schema for ms_langganan ===")
out, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SHOW CREATE TABLE dw_erp.v_ms_langganan FORMAT TabSeparated;" """)
print("v_ms_langganan def:\n", out)

out, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SHOW CREATE TABLE dw_erp.ms_langganan FORMAT TabSeparated;" """)
print("ms_langganan def:\n", out)

print("\n=== 5. ClickHouse View & Table Schema for ms_pegawai_hr ===")
out, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SHOW CREATE TABLE dw_erp.v_ms_pegawai_hr FORMAT TabSeparated;" """)
print("v_ms_pegawai_hr def:\n", out)

out, _ = run_ssh("""clickhouse-client --password 'click!EnergyData@202608' --query "SHOW CREATE TABLE dw_erp.ms_pegawai_hr FORMAT TabSeparated;" """)
print("ms_pegawai_hr def:\n", out)
