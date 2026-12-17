import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. TEST SSH INSIDE CONTAINER TO 18.136.130.100 ===")
print(run("docker exec darkosync-backend ssh -v -o ConnectTimeout=10 -o StrictHostKeyChecking=no -i /tmp/key_1781690258984.pem -p 8822 antoni@18.136.130.100 'echo SUCCESS'"))

print("\n=== 2. CHECK RUNNING SSH PROCESSES INSIDE CONTAINER ===")
print(run("docker exec darkosync-backend ps aux"))

print("\n=== 3. CHECK NETSTAT INSIDE CONTAINER ===")
print(run("docker exec darkosync-backend ss -tlpn | grep -E '35190|38270'"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
