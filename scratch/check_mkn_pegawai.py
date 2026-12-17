import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script = """
import subprocess

def run_cmd(cmd):
    return subprocess.check_output(cmd, shell=True, text=True).strip()

pg_cnt = run_cmd("PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c 'SELECT count(1) FROM sch_erp_hr.mhs_pegawai_hr;'")
ch_cnt = run_cmd("clickhouse-client --password 'click!EnergyData@202608' --query \\"SELECT count() FROM dw_erp.v_ms_pegawai_hr WHERE kode_perusahaan = 'P003'\\"")

print(f'MKN MS-PEGAWAI-HR -> PG: {pg_cnt}, CH: {ch_cnt}')
"""

upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/check_mkn.py']
subprocess.run(upload_cmd, input=script, text=True, check=True)

exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/check_mkn.py && rm -f /tmp/check_mkn.py']
res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("ERR:", res.stderr)
