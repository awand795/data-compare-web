import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== MVs for ms_langganan ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT name 
FROM system.tables 
WHERE database = 'dw_erp' AND name LIKE 'mv_ms_langganan_%'
ORDER BY name;
" """
out, _ = run_ssh(cmd)
print(out)

print("=== MVs for ms_pegawai_hr ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT name 
FROM system.tables 
WHERE database = 'dw_erp' AND name LIKE 'mv_ms_pegawai_hr_%'
ORDER BY name;
" """
out, _ = run_ssh(cmd)
print(out)
