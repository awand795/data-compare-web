import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/source-p001_ssi_erp-shared/config")
cfg = json.loads(out)
tables = cfg.get("table.include.list", "").split(",")
print(f"Total tables in source-p001_ssi_erp-shared: {len(tables)}")
print("Does it have sch_erp_system.mhs_langganan?", "sch_erp_system.mhs_langganan" in tables)
print("Does it have sch_erp_hr.mhs_pegawai_hr?", "sch_erp_hr.mhs_pegawai_hr" in tables)
print("Does it have sch_erp_hr.mhs_cabang_hr?", "sch_erp_hr.mhs_cabang_hr" in tables)
print("Does it have sch_erp_system.mhd_lookup?", "sch_erp_system.mhd_lookup" in tables)

print("\nAll tables in source-p001_ssi_erp-shared:")
for t in sorted(tables):
    print(" ", t)
