import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess, time

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. KILL HUNG AUTOSSH & SSH PROCESSES FOR 35190 AND 38270 ===")
print(run("docker exec darkosync-backend sh -c 'kill -9 58 84 368725 369971 2>/dev/null || true'"))
print(run("docker exec darkosync-backend sh -c 'pkill -9 -f 35190 || true'"))
print(run("docker exec darkosync-backend sh -c 'pkill -9 -f 38270 || true'"))

print("\n=== 2. WAIT 35 SECONDS FOR JAVA AUTO-HEAL TO TRIGGER (runs every 30s) ===")
time.sleep(35)

print("\n=== 3. CHECK NEW AUTOSSH / SSH PROCESSES ===")
print(run("docker exec darkosync-backend ps -ef | grep -E '35190|38270' | grep -v grep"))

print("\n=== 4. CHECK NETSTAT FOR 35190 AND 38270 ===")
print(run("netstat -tlpn | grep -E '35190|38270'"))

print("\n=== 5. CHECK BACKEND RECENT LOGS ===")
print(run("docker logs --tail 30 darkosync-backend"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
