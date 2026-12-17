import paramiko

key = paramiko.RSAKey.from_private_key_file("C:/Users/awand/Downloads/awanda.pem")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect("94.237.69.119", port=8822, username="awanda", pkey=key, timeout=10)

cron_line = "0 1 29 8 * docker update --restart unless-stopped metabase >> /home/awanda/metabase_update.log 2>&1"
update_cmd = f"(crontab -l 2>/dev/null | grep -v 'metabase'; echo '{cron_line}') | crontab -"

stdin, stdout, stderr = ssh.exec_command(update_cmd)
err = stderr.read().decode('utf-8').strip()
if err:
    print("Error updating crontab:", err)

stdin, stdout, stderr = ssh.exec_command("crontab -l")
print("=== UPDATED CRONTAB ON SERVER ===")
print(stdout.read().decode('utf-8').strip())

ssh.close()
