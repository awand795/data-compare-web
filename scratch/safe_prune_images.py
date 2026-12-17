import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. PRE-CHECK RUNNING CONTAINERS ===")
print(run("docker ps --format '{{.Names}}: {{.Image}} ({{.Status}})'"))

print("\n=== 2. RUNNING DOCKER IMAGE PRUNE -A (SAFE: ONLY UNUSED IMAGES, NO VOLUMES TOUCHED) ===")
print(run("docker image prune -a -f"))

print("\n=== 3. POST-CHECK DOCKER SYSTEM DF ===")
print(run("docker system df"))

print("\n=== 4. POST-CHECK RUNNING CONTAINERS ===")
print(run("docker ps --format '{{.Names}}: {{.Image}} ({{.Status}})'"))

print("\n=== 5. POST-CHECK DISK USAGE (df -h /) ===")
print(run("df -h /"))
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
