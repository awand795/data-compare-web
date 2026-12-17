import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'C:/Users/awand/Downloads/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout.strip(), res.stderr.strip()

print("=== 1. DOCKER SERVICE ENABLED ON BOOT ===")
out, _ = run_ssh("systemctl is-enabled docker")
print("Docker enabled:", out)

print("\n=== 2. DOCKER SWARM STACKS & SERVICES ===")
out, _ = run_ssh("sudo docker stack ls; echo '---'; sudo docker service ls")
print(out)

print("\n=== 3. ALL DOCKER CONTAINERS (ps -a) ===")
out, _ = run_ssh("sudo docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Restart}}\t{{.Image}}'")
print(out)

print("\n=== 4. METABASE SPECIFIC CHECK ===")
out, _ = run_ssh("sudo docker ps -a | grep -i metabase; sudo docker inspect metabase 2>/dev/null | grep -i -E '(RestartPolicy|HostConfig|State|Path)' | head -n 30")
print(out)

print("\n=== 5. SYSTEMD SERVICES (kafka, zookeeper, metabase, etc.) ===")
out, _ = run_ssh("systemctl list-unit-files | grep -E '(kafka|zookeeper|connect|metabase|clickhouse|darko)'")
print(out)
