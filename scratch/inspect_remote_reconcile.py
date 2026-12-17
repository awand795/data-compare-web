import subprocess

remote_code = r'''import subprocess

print("Lines 105-125 of /home/awanda/nightly_reconcile_mbi_mpi.py:")
try:
    print(subprocess.check_output("sed -n '105,130p' /home/awanda/nightly_reconcile_mbi_mpi.py", shell=True, text=True))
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
print("STDOUT:\n", res.stdout)
