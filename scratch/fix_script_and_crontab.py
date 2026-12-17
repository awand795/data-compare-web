import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

# 1. Update /home/awanda/nightly_reconcile_mbi_mpi.py
with open('/home/awanda/nightly_reconcile_mbi_mpi.py', 'r') as f:
    content = f.read()

if 'import subprocess' not in content:
    # Insert import subprocess at the top
    content = content.replace('import psycopg2', 'import psycopg2\nimport subprocess')
    with open('/home/awanda/nightly_reconcile_mbi_mpi.py', 'w', newline='\n') as f:
        f.write(content)
    print("Added 'import subprocess' to /home/awanda/nightly_reconcile_mbi_mpi.py")
else:
    print("'import subprocess' already present")

# 2. Fix Crontab CRLF / \r\r\n issue
raw_crontab = subprocess.check_output("crontab -l", shell=True)
clean_crontab = raw_crontab.replace(b'\r', b'')

p = subprocess.Popen("crontab -", shell=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
stdout, stderr = p.communicate(input=clean_crontab)

print("Crontab update status:", p.returncode, stderr.decode('utf-8'))

# Verify new crontab
new_raw = subprocess.check_output("crontab -l", shell=True)
print("New crontab repr:", repr(new_raw))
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
