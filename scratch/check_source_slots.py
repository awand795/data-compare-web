import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

cmd = "curl -s http://127.0.0.1:8081/api/dwh/replication-slots"
stdin, stdout, stderr = ssh.exec_command(cmd)
slots_json = stdout.read().decode()
print("=== API /replication-slots RESPONSE ===")
print(slots_json)

ssh.close()
