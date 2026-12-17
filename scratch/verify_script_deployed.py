import subprocess

remote_code = r'''import subprocess

print("Permissions:")
print(subprocess.check_output("ls -l /home/awanda/nightly_reconcile_mbi_mpi.py", shell=True, text=True))

print("Current crontab schedule:")
print(subprocess.check_output("crontab -l | grep reconcile", shell=True, text=True))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("STDOUT:\n", res.stdout)
