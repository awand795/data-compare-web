import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. CHECK /tmp/key_* FILES ===")
print(run("ls -la /tmp/key_*"))

print("\n=== 2. CHECK /tmp/key_1781690258984.pem PERMISSIONS & OWNER ===")
print(run("ls -la /tmp/key_1781690258984.pem"))

print("\n=== 3. CHECK IF /tmp/key_1781690258984.pem CAN BE READ AS awanda ===")
print(run("head -n 2 /tmp/key_1781690258984.pem"))

print("\n=== 4. CHECK WHO RUNS AUTOSSH / SSH ===")
print(run("ps -o user,pid,cmd -C ssh"))

print("\n=== 5. CHECK BACKEND CODE OR LOGS FOR SSH TUNNEL CREATION ===")
print(run("docker logs darkosync-backend 2>&1 | grep -i 'tunnel' | tail -n 25"))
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
