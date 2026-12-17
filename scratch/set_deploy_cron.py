import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

# 1. Check current crontab
raw = subprocess.check_output("crontab -l", shell=True, text=True)
lines = [l.strip() for l in raw.splitlines() if l.strip()]

deploy_cron = "0 23 * * * /bin/bash /home/awanda/darkosync/deploy.sh >> /home/awanda/darkosync/deploy.log 2>&1"

# Filter out any existing deploy.sh lines to avoid duplicates
clean_lines = [l for l in lines if 'deploy.sh' not in l]
clean_lines.append(deploy_cron)

new_crontab = "\n".join(clean_lines) + "\n"

# Write back to crontab
p = subprocess.run("crontab -", input=new_crontab, shell=True, text=True, capture_output=True)
print("Crontab update returncode:", p.returncode)

# Verify updated crontab
verified = subprocess.check_output("crontab -l", shell=True, text=True)
print("\n=== VERIFIED CRONTAB ON SERVER ===")
print(verified)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
