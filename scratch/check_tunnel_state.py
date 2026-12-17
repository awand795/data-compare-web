import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. CHECK STATUS OF PID 2548769 ===")
print(run("cat /proc/2548769/status | grep -E 'State|VmRSS|FDSize' 2>/dev/null"))
print(run("cat /proc/2548769/wchan 2>/dev/null"))

print("\n=== 2. CHECK STATUS OF PID 2551268 ===")
print(run("cat /proc/2551268/status | grep -E 'State|VmRSS|FDSize' 2>/dev/null"))
print(run("cat /proc/2551268/wchan 2>/dev/null"))

print("\n=== 3. CHECK TCP SOCKETS OF PROCESS ===")
print(run("cat /proc/net/tcp | grep -i 8976 2>/dev/null")) # 35190 in hex is 8976
print(run("cat /proc/net/tcp | grep -i 957E 2>/dev/null")) # 38270 in hex is 957E

print("\n=== 4. TEST RUNNING AUTOSSH MANUALLY FOR 35190 ===")
cmd = "docker exec darkosync-backend autossh -M 0 -N -o StrictHostKeyChecking=no -o ServerAliveInterval=15 -o ServerAliveCountMax=3 -o ExitOnForwardFailure=yes -i /tmp/key_1781690258984.pem -p 8822 -L 0.0.0.0:35191:mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com:8832 antoni@18.136.130.100 & sleep 3 && netstat -tlpn | grep 35191"
print(run(cmd))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
