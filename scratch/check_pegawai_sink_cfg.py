import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== SINK CONNECTOR FULL CONFIG: sink-clickhouse-ms_pegawai_hr-1787123493291 ===")
out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/sink-clickhouse-ms_pegawai_hr-1787123493291/config")
cfg = json.loads(out)
for k, v in sorted(cfg.items()):
    print(f"  {k}: {v}")
