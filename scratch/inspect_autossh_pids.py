import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. ALL AUTOSSH AND SSH FOR 35190 AND 38270 ===")
print(run("ps -ef | grep -E '35190|38270' | grep -v grep"))

print("\n=== 2. ARE PORTS 35190 AND 38270 IN NETSTAT? ===")
print(run("netstat -tlpn | grep -E '35190|38270'"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
