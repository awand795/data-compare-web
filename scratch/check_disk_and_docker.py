import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e:
        return f"Error: {e}"

print("=== 1. DISK USAGE (df -h) ===")
print(run("df -h"))

print("\n=== 2. DOCKER SYSTEM DF ===")
print(run("docker system df"))

print("\n=== 3. RUNNING CONTAINERS ===")
print(run("docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Size}}'"))

print("\n=== 4. STOPPED / EXITED CONTAINERS ===")
print(run("docker ps -a --filter 'status=exited' --filter 'status=created' --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'"))

print("\n=== 5. DANGLING IMAGES (<none>) ===")
print(run("docker images -f 'dangling=true' --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}'"))

print("\n=== 6. UNUSED IMAGES (Full list summary) ===")
print(run("docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}\t{{.CreatedAt}}' | head -n 30"))

print("\n=== 7. DOCKER VOLUMES ===")
print(run("docker volume ls"))

print("\n=== 8. BUILD CACHE ===")
print(run("docker builder du"))
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
with open("scratch/disk_inspect.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print(res.stdout[:3500])
