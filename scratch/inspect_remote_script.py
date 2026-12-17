import subprocess

remote_code = r'''import subprocess

with open("/home/awanda/nightly_reconcile_mbi_mpi.py") as f:
    content = f.read()

print("File length:", len(content))
print("Lines count:", len(content.splitlines()))

# Check the exact bug line:
for i, line in enumerate(content.splitlines()):
    if "split('\\\\n')" in line or "split('\\n')" in line or "cols = [c for c in cols_raw" in line:
        print(f"Line {i+1}: {line}")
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
