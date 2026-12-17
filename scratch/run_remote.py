import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

def run_remote_python(code):
    upload_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'cat > /tmp/runner.py']
    subprocess.run(upload_cmd, input=code, text=True, check=True)
    exec_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', 'python3 /tmp/runner.py && rm -f /tmp/runner.py']
    res = subprocess.run(exec_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(res.stdout)
    if res.stderr:
        print("ERR:", res.stderr)

if __name__ == '__main__':
    code = """
import subprocess

def run_ch(q):
    res = subprocess.run(['clickhouse-client', '--database', 'dw_erp', '--password', 'click!EnergyData@202608', '--query', q], capture_output=True, text=True)
    if res.returncode != 0:
        raise Exception(f'CH Error: {res.stderr}')
    return res.stdout.strip()

print("Testing single PK...")
run_ch("ALTER TABLE dw_erp.trh_pemindahan_barang DELETE WHERE kode_perusahaan='P201' AND no_tran IN ('TEST1', 'TEST2')")
print("Testing multi PK...")
run_ch("ALTER TABLE dw_erp.trm_harga_pokok_tran DELETE WHERE kode_perusahaan='P201' AND (kode_tran, no_tran, no_ref, kode_cabang, kode_barang) IN (('A', 'B', 'C', 'D', 'E'))")
print("Success!")
"""
    run_remote_python(code)
