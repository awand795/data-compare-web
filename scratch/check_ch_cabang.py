import subprocess

remote_code = r'''import subprocess

# Check clickhouse service
ps = subprocess.check_output("ps aux | grep -i clickhouse | grep -v grep", shell=True, text=True)
print("ClickHouse processes:\n", ps)

# Check clickhouse-client query
try:
    ch = subprocess.check_output("clickhouse-client --query 'SHOW TABLES LIKE \"%cabang%\"'", shell=True, text=True)
    print("ClickHouse cabang tables:\n", ch)
    
    ch_rows = subprocess.check_output("clickhouse-client --query \"SELECT * FROM v_ms_cabang WHERE kode_perusahaan = 'P001' FORMAT Vertical\"", shell=True, text=True)
    print("ClickHouse v_ms_cabang P001:\n", ch_rows)

    ch_def = subprocess.check_output("clickhouse-client --query \"SHOW CREATE TABLE v_ms_cabang\"", shell=True, text=True)
    print("v_ms_cabang definition:\n", ch_def)
except Exception as e:
    print("ClickHouse query err:", e)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True)
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
