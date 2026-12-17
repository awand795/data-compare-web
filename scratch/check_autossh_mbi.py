import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess, socket

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. CHECK AUTOSSH PROCESSES ===")
print(run("ps aux | grep -iE 'autossh|ssh.*-L|ssh.*-R' | grep -v grep"))

print("\n=== 2. CHECK SYSTEMD AUTOSSH SERVICES ===")
print(run("systemctl list-unit-files | grep -i autossh"))
print(run("systemctl list-units | grep -i autossh"))

print("\n=== 3. CHECK AUTOSSH SERVICE DEFINITIONS ===")
print(run("ls -la /etc/systemd/system/*autossh* 2>/dev/null"))
print(run("cat /etc/systemd/system/*autossh* 2>/dev/null"))

print("\n=== 4. CHECK JOURNALCTL FOR AUTOSSH (Recent logs) ===")
print(run("journalctl -u '*autossh*' --since '1 hour ago' --no-pager | tail -n 30"))

print("\n=== 5. CHECK LISTENING PORTS (e.g. 35190 or other forwarded ports) ===")
print(run("ss -tlpn | grep -E '35190|8832|ssh'"))

print("\n=== 6. CHECK DIRECT CONNECTIVITY TO RDS mbidarkopos ===")
host = "mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com"
port = 8832
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5)
    s.connect((host, port))
    s.close()
    print(f"Direct connection to {host}:{port} -> SUCCESS (PORT IS OPEN)")
except Exception as e:
    print(f"Direct connection to {host}:{port} -> FAILED: {e}")

print("\n=== 7. TEST POSTGRES CONNECTION TO MBI (Direct & Local Tunnel) ===")
import psycopg2
# Test direct RDS
try:
    c = psycopg2.connect(host=host, port=port, dbname="mbidarkopos", user="dbadmin", password="PosMedan", connect_timeout=5)
    print("Direct RDS connection to mbidarkopos -> SUCCESS!")
    c.close()
except Exception as e:
    print("Direct RDS connection to mbidarkopos -> FAILED:", e)

# Test 127.0.0.1:35190
try:
    c = psycopg2.connect(host="127.0.0.1", port=35190, dbname="mbidarkopos", user="dbadmin", password="PosMedan", connect_timeout=5)
    print("Local tunnel connection (127.0.0.1:35190) to mbidarkopos -> SUCCESS!")
    c.close()
except Exception as e:
    print("Local tunnel connection (127.0.0.1:35190) to mbidarkopos -> FAILED:", e)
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
