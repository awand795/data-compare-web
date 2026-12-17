import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== CRONTAB USER: awanda ===")
print(run("crontab -l"))

print("\n=== /etc/crontab ===")
print(run("cat /etc/crontab"))

print("\n=== /etc/cron.d/ ===")
print(run("ls -la /etc/cron.d/ && head -n 50 /etc/cron.d/*"))

print("\n=== SYSTEMD TIMERS (Active) ===")
print(run("systemctl list-timers --no-pager"))

print("\n=== RECENT RUN /home/awanda/nightly_optimize.log ===")
print(run("tail -n 20 /home/awanda/nightly_optimize.log"))

print("\n=== RECENT RUN /home/awanda/nightly_reconcile_mbi_mpi.log ===")
print(run("tail -n 20 /home/awanda/nightly_reconcile_mbi_mpi.log"))

print("\n=== RECENT RUN /home/awanda/scrape_erp.log ===")
print(run("tail -n 20 /home/awanda/scrape_erp.log"))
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
