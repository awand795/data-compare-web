import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. CRONTAB RAW (repr) ===")
raw_crontab = subprocess.check_output("crontab -l", shell=True)
print(repr(raw_crontab))

print("\n=== 2. JOURNALCTL FOR CRON ===")
print(run("journalctl -u cron --since 'today' --no-pager | tail -n 40"))

print("\n=== 3. CRON SERVICE STATUS ===")
print(run("systemctl status cron"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
