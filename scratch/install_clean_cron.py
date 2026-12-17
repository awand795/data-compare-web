import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

clean_cron_text = """0 2 * * * python3 /home/awanda/nightly_optimize.py >> /home/awanda/nightly_optimize.log 2>&1
0 22 * * * docker exec mcp_app php artisan app:scrape-erp >> /home/awanda/scrape_erp.log 2>&1
30 22 * * * python3 /home/awanda/nightly_reconcile_mbi_mpi.py >> /home/awanda/nightly_reconcile_mbi_mpi.log 2>&1
25 7 * * * python3 /home/awanda/nightly_reconcile_mbi_mpi.py >> /home/awanda/nightly_reconcile_mbi_mpi.log 2>&1
"""

with open("/tmp/clean_cron.txt", "wb") as f:
    f.write(clean_cron_text.replace("\r", "").encode("utf-8"))

res = subprocess.run(["crontab", "/tmp/clean_cron.txt"], capture_output=True, text=True)
print("Crontab install returncode:", res.returncode, res.stderr)

out = subprocess.check_output(["crontab", "-l"])
print("New crontab bytes repr:")
print(repr(out))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
