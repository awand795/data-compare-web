import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def q_ch(sql):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--database", "dw_erp", "--query", sql], capture_output=True, text=True)
    return p.stdout.strip()

print("=== 1. SHOW CREATE VIEW dw_erp.v_ms_pegawai_hr ===")
print(q_ch("SHOW CREATE TABLE dw_erp.v_ms_pegawai_hr;"))

print("\n=== 2. SHOW CREATE TABLE dw_erp.ms_pegawai_hr ===")
print(q_ch("SHOW CREATE TABLE dw_erp.ms_pegawai_hr;"))

print("\n=== 3. ALL MVS FEEDING ms_pegawai_hr ===")
print(q_ch("SELECT name, engine, as_select FROM system.tables WHERE database='dw_erp' AND (name LIKE '%pegawai%' OR as_select LIKE '%ms_pegawai_hr%') FORMAT Vertical;"))

print("\n=== 4. CLICKHOUSE ROWS IN ms_pegawai_hr WHERE kode_perusahaan='P011' ===")
print(q_ch("SELECT * FROM dw_erp.ms_pegawai_hr WHERE kode_perusahaan='P011' FORMAT Vertical;"))

print("\n=== 5. CLICKHOUSE ROWS IN v_ms_pegawai_hr WHERE kode_perusahaan='P011' ===")
print(q_ch("SELECT * FROM dw_erp.v_ms_pegawai_hr WHERE kode_perusahaan='P011' FORMAT Vertical;"))

print("\n=== 6. KAFKA TOPIC OFFSETS FOR BPI PEGAWAI ===")
print(subprocess.check_output("/opt/kafka_2.13-3.7.1/bin/kafka-run-class.sh kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p011_bpi_erp_sch_erp_hr_mhs_pegawai_hr --time -1", shell=True, text=True).strip())
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)
