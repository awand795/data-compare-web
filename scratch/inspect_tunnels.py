import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

stdin, stdout, stderr = ssh.exec_command("ps aux | grep -E 'ssh|autossh' | grep -v grep")
print("SSH PROCESSES ON SERVER:")
print(stdout.read().decode())

# Check inside backend container
stdin, stdout, stderr = ssh.exec_command("docker exec darkosync-backend ps aux 2>/dev/null || true")
print("PROCESSES INSIDE BACKEND CONTAINER:")
print(stdout.read().decode())

ssh.close()
