import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

out, _ = run_ssh("curl -s http://127.0.0.1:8083/connectors/source-p201_mbi_erp_pos-shared/config")
cfg = json.loads(out)
print("database.hostname:", cfg.get("database.hostname"))
print("database.port:", cfg.get("database.port"))
print("database.user:", cfg.get("database.user"))

# Also check running ssh tunnels on the server
out_ps, _ = run_ssh("ps aux | grep -E 'ssh.*(mbidarkopos|18.136.130.100|antoni)'")
print("\nRunning MBI SSH tunnels:\n", out_ps)
