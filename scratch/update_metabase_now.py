import paramiko

key = paramiko.RSAKey.from_private_key_file("C:/Users/awand/Downloads/awanda.pem")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect("94.237.69.119", port=8822, username="awanda", pkey=key, timeout=10)

print("=== 1. REMOVING METABASE CRON ENTRY ===")
remove_cron_cmd = "(crontab -l 2>/dev/null | grep -v 'metabase') | crontab -"
stdin, stdout, stderr = ssh.exec_command(remove_cron_cmd)
err = stderr.read().decode('utf-8').strip()
if err:
    print("Cron update error:", err)

stdin, stdout, stderr = ssh.exec_command("crontab -l")
print("Active crontab:")
print(stdout.read().decode('utf-8').strip())

print("\n=== 2. RUNNING DOCKER UPDATE UNLESS-STOPPED ===")
stdin, stdout, stderr = ssh.exec_command("docker update --restart unless-stopped metabase")
out = stdout.read().decode('utf-8').strip()
err = stderr.read().decode('utf-8').strip()
print("Output:", out)
if err:
    print("Error:", err)

print("\n=== 3. VERIFYING METABASE STATUS & UPTIME ===")
stdin, stdout, stderr = ssh.exec_command("docker inspect metabase --format 'Name: {{.Name}} | Status: {{.State.Status}} | Uptime: Running since {{.State.StartedAt}} | RestartPolicy: {{.HostConfig.RestartPolicy.Name}}'")
print(stdout.read().decode('utf-8').strip())

ssh.close()
