import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

print("=== FD of PID 368725 ===")
print(subprocess.check_output("docker exec darkosync-backend ls -l /proc/368725/fd", shell=True, text=True))

print("=== FD of PID 369971 ===")
print(subprocess.check_output("docker exec darkosync-backend ls -l /proc/369971/fd", shell=True, text=True))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
