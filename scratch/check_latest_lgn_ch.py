import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT 
    max(input_dt), 
    max(update_dt), 
    max(sync_dt) 
FROM dw_erp.ms_langganan 
WHERE kode_perusahaan = 'P001';
" """
out, _ = run_ssh(cmd)
print("Latest dates in ClickHouse for P001 ms_langganan:\n", out.strip())
