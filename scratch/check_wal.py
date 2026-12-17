import paramiko
import json

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

# 1. Check Debezium connectors status
cmd1 = "curl -s http://127.0.0.1:8083/connectors?expand=status"
stdin, stdout, stderr = ssh.exec_command(cmd1)
raw_debezium = stdout.read().decode('utf-8', errors='replace')
try:
    deb_data = json.loads(raw_debezium)
    print("=== DEBEZIUM CONNECTORS STATUS ===")
    for cname, cinfo in deb_data.items():
        if cname.startswith("source-"):
            connector_state = cinfo.get("status", {}).get("connector", {}).get("state", "UNKNOWN")
            tasks = cinfo.get("status", {}).get("tasks", [])
            task_states = [t.get("state") for t in tasks]
            print(f"{cname}: Connector={connector_state}, Tasks={task_states}")
except Exception as e:
    print("Error parsing debezium:", e, raw_debezium[:200])

ssh.close()
