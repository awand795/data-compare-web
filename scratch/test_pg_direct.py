import paramiko
import io
import socket
import urllib.request
import json

backend_api = "http://localhost:5300/api"
req = urllib.request.Request(f"{backend_api}/connections")
res = urllib.request.urlopen(req)
connections = json.loads(res.read().decode('utf-8'))
conn = next(c for c in connections if c.get("name") == "P001-SSI-ERP")

key_str = conn.get("sshKeyFile")
key = paramiko.RSAKey.from_private_key(io.StringIO(key_str))

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect("52.77.168.121", port=2233, username="antoni", pkey=key, timeout=10)

print("--- Testing direct socket from Bastion ---")
transport = ssh.get_transport()

for host in [
    "mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "bpidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com"
]:
    for port in [8832, 5432]:
        try:
            channel = transport.open_channel("direct-tcpip", (host, port), ("127.0.0.1", 0))
            print(f"Direct connection to {host}:{port} -> SUCCESS!")
            channel.close()
        except Exception as e:
            print(f"Direct connection to {host}:{port} -> FAILED: {e}")

ssh.close()
