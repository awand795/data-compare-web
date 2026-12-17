import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. DISK USAGE TOP DIRECTORIES IN / ===")
print(run("du -h -d 1 / 2>/dev/null | sort -hr | head -n 15"))

print("\n=== 2. /var/lib/docker USAGE ===")
print(run("du -h -d 1 /var/lib/docker 2>/dev/null | sort -hr | head -n 10"))

print("\n=== 3. /var/log USAGE ===")
print(run("du -h -d 1 /var/log 2>/dev/null | sort -hr | head -n 10"))

print("\n=== 4. JOURNALCTL DISK USAGE ===")
print(run("journalctl --disk-usage"))

print("\n=== 5. HOME DIRECTORY USAGE ===")
print(run("du -h -d 1 /home/awanda 2>/dev/null | sort -hr | head -n 10"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
