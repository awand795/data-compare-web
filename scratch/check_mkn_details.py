import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== 1. MKN sch_erp_hr.mhs_pegawai_hr breakdown by kode_perusahaan ===")
cmd = "PGPASSWORD='MknJakarta' psql -h 127.0.0.1 -p 38689 -U dbadmin -d mkndarkoerp -c 'SELECT kode_perusahaan, count(*) FROM sch_erp_hr.mhs_pegawai_hr GROUP BY kode_perusahaan;'"
out, _ = run_ssh(cmd)
print(out)

print("=== 2. Check MKN schedule compare query for MS-PEGAWAI-HR ===")
cmd2 = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "
SELECT mappings FROM sch_sync.schedules WHERE id = '29d4a1ba-9591-4cd1-a1b7-30ce3ad56178';
" """
out2, _ = run_ssh(cmd2)
import json
try:
    m = json.loads(out2)
    for row in m:
        for line in row.get("customQuerySource", "").split("\n"):
            if "PEGAWAI-HR" in line:
                print("MKN Schedule Source Query:\n ", line)
        for line in row.get("customQueryTarget", "").split("\n"):
            if "PEGAWAI-HR" in line:
                print("MKN Schedule Target Query:\n ", line)
except Exception as e:
    print("Error parsing schedule:", e)
