import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

sql = """
SELECT pid, usename, state, now() - xact_start AS xact_age, now() - query_start AS query_age, wait_event_type, wait_event, query 
FROM pg_stat_activity 
WHERE pid IN (28281, 29268);
"""
cmd = f"""PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -c "{sql}" """
stdin, stdout, stderr = ssh.exec_command(cmd)
print(stdout.read().decode())

ssh.close()
