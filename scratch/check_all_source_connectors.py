import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

source_connectors = [
    "source-p001_ssi_erp-shared",
    "source-p003_mkn_erp-shared",
    "source-p011_bpi_erp-shared",
    "source-p201_mbi_erp_pos-shared",
    "source-p203_mpi_erp_pos-shared"
]

print("=== Checking sch_erp_system.mhs_langganan in all source connectors ===")
for conn in source_connectors:
    out, _ = run_ssh(f"curl -s http://127.0.0.1:8083/connectors/{conn}/config")
    try:
        cfg = json.loads(out)
        tbls = cfg.get("table.include.list", "").split(",")
        has_lgn = "sch_erp_system.mhs_langganan" in tbls
        has_pgw = "sch_erp_hr.mhs_pegawai_hr" in tbls
        print(f"{conn}:")
        print(f"  - mhs_langganan: {has_lgn}")
        print(f"  - mhs_pegawai_hr: {has_pgw}")
    except Exception as e:
        print(f"{conn}: error {e}")
