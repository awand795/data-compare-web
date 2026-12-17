import subprocess, sys, socket

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess, socket

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. CHECK BASTION HOST (18.136.130.100:8822) CONNECTIVITY ===")
host = "18.136.130.100"
port = 8822
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5)
    s.connect((host, port))
    s.close()
    print(f"Connection to Bastion {host}:{port} -> SUCCESS!")
except Exception as e:
    print(f"Connection to Bastion {host}:{port} -> FAILED: {e}")

print("\n=== 2. CHECK PROCESS FD /proc/2548769/fd ===")
print(run("ls -l /proc/2548769/fd 2>/dev/null"))

print("\n=== 3. TEST SSH TO BASTION WITH KEY /tmp/key_1781690258984.pem ===")
print(run("ssh -v -o ConnectTimeout=5 -o StrictHostKeyChecking=no -i /tmp/key_1781690258984.pem -p 8822 antoni@18.136.130.100 'echo SUCCESS'"))

print("\n=== 4. HOW ARE THESE SSH TUNNELS MANAGED? ===")
# Is there a script or is Spring Boot Backend managing it?
# In Spring Boot backend, ConnectionManagerService or SshTunnelService spawns ssh processes!
print(run("ps -ef | grep 2548769"))
print(run("cat /proc/2548769/status | grep PPid"))
ppid = run("cat /proc/2548769/status | grep PPid").split()[-1]
print("Parent process of tunnel:", run(f"ps -fp {ppid}"))

print("\n=== 5. CHECK BACKEND LOGS FOR SSH / MBI ===")
print(run("tail -n 50 /home/awanda/darkosync/backend.log 2>/dev/null || docker logs --tail 50 darkosync-backend"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)
