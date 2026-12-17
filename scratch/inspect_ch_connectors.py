import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== 1. Kafka Connect Connectors ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors")
print("Connectors list:", out)

print("\n=== 2. ClickHouse Views and Tables for langganan and pegawai_hr ===")
ch_sql = """clickhouse-client --query "SHOW TABLES FROM dw_erp LIKE '%langganan%';" """
out, _ = run_ssh(ch_sql)
print("Clickhouse langganan tables:\n", out)

ch_sql2 = """clickhouse-client --query "SHOW TABLES FROM dw_erp LIKE '%pegawai%';" """
out, _ = run_ssh(ch_sql2)
print("Clickhouse pegawai tables:\n", out)

print("\n=== 3. ClickHouse View Definitions ===")
out, _ = run_ssh("""clickhouse-client --query "SHOW CREATE TABLE dw_erp.v_ms_langganan FORMAT TabSeparated;" """)
print("v_ms_langganan:\n", out)

out, _ = run_ssh("""clickhouse-client --query "SHOW CREATE TABLE dw_erp.v_ms_pegawai_hr FORMAT TabSeparated;" """)
print("v_ms_pegawai_hr:\n", out)
