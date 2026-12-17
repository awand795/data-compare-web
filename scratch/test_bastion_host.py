import urllib.request
import json
import os
import subprocess

key_path = "/tmp/antoni_rsa"

hosts_to_test = [
    "mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "bpidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "ssi-darkoerp-db.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com",
    "bpi-darkoerp-db.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com"
]

print("Testing RDS hosts via Bastion SSH (Python socket)...")
for h in hosts_to_test:
    py_cmd = f"python3 -c \\\"import socket; print('8832:', socket.socket().connect_ex(('{h}', 8832)), '5432:', socket.socket().connect_ex(('{h}', 5432)))\\\""
    cmd = f"ssh -o StrictHostKeyChecking=no -i {key_path} -p 2233 antoni@52.77.168.121 \"{py_cmd}\""
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(f"Host {h}: {res.stdout.strip()} {res.stderr.strip()}")
