import subprocess
import json
import time

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

# 1. Fetch current config
out, err = run_ssh("curl -s http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
cfg = json.loads(out)

current_tables = set(t.strip() for t in cfg.get("table.include.list", "").split(",") if t.strip())
print(f"Current table count: {len(current_tables)}")

# Tables to add
to_add = [
    "sch_erp_system.mhs_langganan",
    "sch_erp_system.mhd_langganan_group",
    "sch_erp_system.mhm_langganan_group"
]

for t in to_add:
    current_tables.add(t)

new_tables_str = ",".join(sorted(current_tables))
cfg["table.include.list"] = new_tables_str
print(f"New table count: {len(current_tables)}")
print("Does it include mhs_langganan?", "sch_erp_system.mhs_langganan" in current_tables)

# 2. Put new config
payload = json.dumps(cfg)
escaped_payload = payload.replace("'", "'\\''")
cmd = f"""curl -s -X PUT -H 'Content-Type: application/json' -d '{escaped_payload}' http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config"""
out, err = run_ssh(cmd)
print("PUT response:\n", out[:300])

time.sleep(3)

# 3. Check connector status
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/status")
print("Connector status:\n", out)
