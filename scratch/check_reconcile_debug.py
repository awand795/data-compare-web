import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. TAIL OF nightly_reconcile_mbi_mpi.log ===")
print(run("tail -n 50 /home/awanda/nightly_reconcile_mbi_mpi.log"))

print("\n=== 2. GREP CRON IN /var/log/syslog OR auth.log for 07:25 ===")
print(run("grep -i 'reconcile' /var/log/syslog | tail -n 20"))
print(run("grep 'CRON.*awanda' /var/log/syslog | tail -n 20"))

print("\n=== 3. VIEW /home/awanda/nightly_reconcile_mbi_mpi.py ===")
print(run("cat /home/awanda/nightly_reconcile_mbi_mpi.py"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
with open("scratch/check_reconcile_debug.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print(res.stdout[:3000])
