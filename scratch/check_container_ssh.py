import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

cmd = "docker exec darkosync-backend ssh -v -o ConnectTimeout=10 -o StrictHostKeyChecking=no -i /tmp/key_1781690258984.pem -p 8822 antoni@18.136.130.100 echo SUCCESS"
p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
print("=== RETURN CODE:", p.returncode)
print("=== STDOUT:", p.stdout)
print("=== STDERR:")
for line in p.stderr.splitlines():
    if any(k in line for k in ['Authenticating', 'Next authentication', 'Will attempt key', 'Offering public key', 'Authentication succeeded', 'Permission denied', 'Failed']):
        print("  ", line)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
