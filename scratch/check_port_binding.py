import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. CHECK PROCESS 368725 AND 369971 ===")
print(run("docker exec darkosync-backend ps -fp 368725,369971"))

print("\n=== 2. CHECK ALL OPEN PORTS IN CONTAINER ===")
print(run("docker exec darkosync-backend netstat -tlpn 2>/dev/null || docker exec darkosync-backend ss -tlpn"))

print("\n=== 3. TRY RUNNING A FRESH FORWARDING COMMAND TO TEST 35190 ===")
# Let's test if port 35190 can be bound
print(run("docker exec darkosync-backend python3 -c \"import socket; s=socket.socket(); s.bind(('0.0.0.0', 35190)); s.listen(1); print('Port 35190 bind SUCCESS'); s.close()\" 2>&1"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
