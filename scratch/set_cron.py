import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

# 1. Ensure executable
ssh.exec_command("chmod +x /home/awanda/deploy.sh")
ssh.exec_command("chmod +x /home/awanda/darkosync/deploy.sh")

# 2. Get current crontab and check if deploy.sh already exists, remove any old deploy.sh line, and add the 23:00 line
setup_cron_cmd = """
(crontab -l 2>/dev/null | grep -v 'deploy.sh'; echo "0 23 * * * /home/awanda/deploy.sh >> /home/awanda/deploy.log 2>&1") | crontab -
"""
stdin, stdout, stderr = ssh.exec_command(setup_cron_cmd)
print("SETUP CRON STDOUT:", stdout.read().decode())
print("SETUP CRON STDERR:", stderr.read().decode())

# 3. Verify updated crontab
stdin, stdout, stderr = ssh.exec_command("crontab -l")
print("=== VERIFIED CRONTAB ===")
print(stdout.read().decode())

ssh.close()
