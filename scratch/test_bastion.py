import paramiko
import io
import urllib.request
import json

backend_api = "http://tasks.backend:8081/api"
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))
conn = next(c for c in connections if c.get("name") == "P001-SSI-ERP")

key_str = conn.get("sshKeyFile")
key = paramiko.RSAKey.from_private_key(io.StringIO(key_str))

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
print("Connecting to SSH Bastion antoni@52.77.168.121:2233...")
ssh.connect("52.77.168.121", port=2233, username="antoni", pkey=key, timeout=10)

print("\n--- Testing network connectivity from Bastion to RDS hosts ---")
for h in [
    "ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "bpidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "ssi-darkoerp-db.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "bpi-darkoerp-db.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com"
]:
    stdin, stdout, stderr = ssh.exec_command(f"nc -zv -w 3 {h} 8832 2>&1 || nc -zv -w 3 {h} 5432 2>&1")
    out = stdout.read().decode('utf-8').strip()
    print(f"Testing {h}: {out}")

ssh.close()
