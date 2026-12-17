import paramiko
import io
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

transport = ssh.get_transport()

rds_hosts = [
    ("mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", "MKN"),
    ("ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", "SSI"),
    ("bpidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", "BPI"),
    ("ssidarkoerp.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", "SSI-2"),
    ("bpidarkoerp.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", "BPI-2"),
    ("darkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com", "DARKO"),
]

ports = [8832, 5432]

print("=== Testing Direct TCP Connection from Bastion to RDS ===")
for host, label in rds_hosts:
    for port in ports:
        try:
            chan = transport.open_channel("direct-tcpip", (host, port), ("127.0.0.1", 0), timeout=5)
            print(f"[{label}] {host}:{port} -> SUCCESS!")
            chan.close()
        except Exception as e:
            print(f"[{label}] {host}:{port} -> FAILED: {e}")

ssh.close()
