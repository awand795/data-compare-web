import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

cmd = "docker exec darkosync-backend ps -ef | grep -E '35190|38270' | grep -v grep"
out = subprocess.check_output(cmd, shell=True, text=True).strip()
print("=== PIDs INSIDE DOCKER CONTAINER FOR 35190 AND 38270 ===")
print(out)
for line in out.splitlines():
    parts = line.split()
    pid = parts[1]
    print(f"\n--- Checking PID {pid} ---")
    print(subprocess.check_output(f"docker exec darkosync-backend ls -l /proc/{pid}/fd", shell=True, text=True))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
