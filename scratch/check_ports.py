import paramiko
import io
import socket
import urllib.request
import json

res = urllib.request.urlopen("http://localhost:5300/api/connections")
conns = json.loads(res.read().decode('utf-8'))
conn = next(c for c in conns if c.get("name") == "P001-SSI-ERP")

key_str = conn.get("sshKeyFile")
key = paramiko.RSAKey.from_private_key(io.StringIO(key_str))

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
print("Connecting to SSH Bastion antoni@52.77.168.121:2233...")
ssh.connect("52.77.168.121", port=2233, username="antoni", pkey=key, timeout=10)
transport = ssh.get_transport()

tests = [
    ("MKN-8832", "mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", 8832),
    ("SSI-8832", "ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", 8832),
    ("SSI-5432", "ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", 5432),
    ("BPI-8832", "bpidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", 8832),
    ("BPI-5432", "bpidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", 5432),
]

for label, host, port in tests:
    try:
        chan = transport.open_channel("direct-tcpip", (host, port), ("127.0.0.1", 0), timeout=5)
        print(f"✅ [{label}] {host}:{port} -> SUCCESS! Channel Opened!")
        chan.close()
    except Exception as e:
        print(f"❌ [{label}] {host}:{port} -> ERROR: {e}")

ssh.close()
