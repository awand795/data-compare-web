import paramiko

key = paramiko.RSAKey.from_private_key_file("C:/Users/awand/Downloads/awanda.pem")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect("94.237.69.119", port=8822, username="awanda", pkey=key, timeout=10)

def exec_cmd(title, cmd):
    print(f"\n==================== {title} ====================")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    out = stdout.read().decode('utf-8', errors='replace').strip()
    err = stderr.read().decode('utf-8', errors='replace').strip()
    if out:
        print(out)
    if err:
        print("[STDERR]", err)

exec_cmd("1. DOCKER SERVICE ON BOOT", "systemctl is-enabled docker")
exec_cmd("2. DOCKER CONTAINERS (ps -a)", "docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Image}}'")
exec_cmd("3. METABASE CONTAINER INSPECT", "docker inspect $(docker ps -aq -f name=metabase) 2>/dev/null | grep -i -E '(RestartPolicy|HostConfig|State|Path|Restart)' | head -n 40")
exec_cmd("4. DOCKER RESTART POLICIES OF ALL CONTAINERS", "docker inspect $(docker ps -aq) --format '{{.Name}}: RestartPolicy={{.HostConfig.RestartPolicy.Name}}, MaximumRetryCount={{.HostConfig.RestartPolicy.MaximumRetryCount}}'")
exec_cmd("5. DOCKER SWARM STACKS & SERVICES", "docker stack ls; echo '---'; docker service ls")
exec_cmd("6. SYSTEMD SERVICES (KAFKA, ZOOKEEPER, METABASE)", "systemctl list-unit-files | grep -E '(kafka|zookeeper|connect|metabase|clickhouse|darko)'")
exec_cmd("7. DOCKER COMPOSE FILES IN USER HOME", "find /home/awanda -maxdepth 3 -name '*compose*.yml' -o -name '*compose*.yaml'")

ssh.close()
