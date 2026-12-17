import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import socket

for port in [35190, 38270]:
    try:
        s = socket.socket()
        s.settimeout(1.5)
        s.connect(('127.0.0.1', port))
        s.close()
        print(f"Port {port} socket check: SUCCESS")
    except Exception as e:
        print(f"Port {port} socket check: FAILED -> {e}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
