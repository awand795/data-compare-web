import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. DOCKER ROOT DIR ===")
print(run("docker info | grep 'Docker Root Dir'"))

print("\n=== 2. TOP DIRS IN /opt ===")
print(run("du -h -d 2 /opt 2>/dev/null | sort -hr | head -n 10"))

print("\n=== 3. TOP FILES IN /var/log ===")
print(run("ls -lhS /var/log | head -n 15"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
