import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

stdin, stdout, stderr = ssh.exec_command("date; timedatectl status 2>/dev/null || true")
print("SERVER DATE & TIME:")
print(stdout.read().decode('utf-8', errors='replace'))

ssh.close()
