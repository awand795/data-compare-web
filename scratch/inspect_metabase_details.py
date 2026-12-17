import paramiko
import json

key = paramiko.RSAKey.from_private_key_file("C:/Users/awand/Downloads/awanda.pem")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect("94.237.69.119", port=8822, username="awanda", pkey=key, timeout=10)

stdin, stdout, stderr = ssh.exec_command("docker inspect metabase")
data = json.loads(stdout.read().decode('utf-8'))
if data:
    c = data[0]
    print("Metabase Name:", c.get("Name"))
    print("Metabase Image:", c.get("Config", {}).get("Image"))
    print("Metabase RestartPolicy:", c.get("HostConfig", {}).get("RestartPolicy"))
    print("Metabase Ports:", c.get("NetworkSettings", {}).get("Ports"))
    print("Metabase Mounts:", c.get("Mounts"))
    print("Metabase Env count:", len(c.get("Config", {}).get("Env", [])))

ssh.close()
