import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

cmd = "docker exec darkosync-backend ssh -v -o ConnectTimeout=10 -o StrictHostKeyChecking=no -o ExitOnForwardFailure=yes -i /tmp/key_1781690258984.pem -p 8822 -L 0.0.0.0:35190:mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com:8832 antoni@18.136.130.100 'echo FORWARD_TEST' 2>&1"
p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
print("=== SSH FORWARD TEST 35190 ===")
print("Exit code:", p.returncode)
print("Output:\n", p.stdout)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
