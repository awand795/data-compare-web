import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

print("=== 1. CONTENT OF /home/awanda/nightly_optimize.py ===")
try:
    print(subprocess.check_output("cat /home/awanda/nightly_optimize.py", shell=True, text=True).strip())
except Exception as e:
    print(e)

print("\n=== 2. LAST RUN OF deploy.log (23:00 WIB DEPLOY) ===")
try:
    print(subprocess.check_output("tail -n 25 /home/awanda/darkosync/deploy.log", shell=True, text=True).strip())
except Exception as e:
    print(e)

print("\n=== 3. LAST RUN OF nightly_reconcile_mbi_mpi.log (22:30 & 07:25) ===")
try:
    print(subprocess.check_output("tail -n 30 /home/awanda/nightly_reconcile_mbi_mpi.log", shell=True, text=True).strip())
except Exception as e:
    print(e)

print("\n=== 4. LAST RUN OF scrape_erp.log (22:00) ===")
try:
    print(subprocess.check_output("tail -n 15 /home/awanda/scrape_erp.log", shell=True, text=True).strip())
except Exception as e:
    print(e)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
with open("scratch/cron_details_out.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print(res.stdout[:2000])
