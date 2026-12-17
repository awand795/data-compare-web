import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''with open('/home/awanda/nightly_reconcile_mbi_mpi.py', 'r') as f:
    lines = f.readlines()

for i, line in enumerate(lines, 1):
    print(f"{i:3d}: {line}", end='')
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
with open("scratch/reconcile_script_full.py", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print("Lines count:", len(res.stdout.splitlines()))
