import subprocess

remote_code = r"""import psycopg2, json, urllib.request

# Check connections from darkosync-backend
# Find backend IP
import subprocess
out = subprocess.check_output("docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' darkosync-backend", shell=True).decode().strip()
print("Backend IP:", out)
try:
    req = urllib.request.urlopen(f"http://{out}:8081/api/connections")
    conns = json.load(req)
    for c in conns:
        if any(k in c.get('name', '') for k in ['MBI', 'MPI', 'MKN', 'SSI', 'BPI']):
            print(f"Name: {c.get('name')}, Host: {c.get('host')}, Port: {c.get('port')}, DB: {c.get('database')}, User: {c.get('username')}")
except Exception as e:
    print("API err:", e)
"""

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True)
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)
