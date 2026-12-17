import subprocess

cron_cmd = '0 23 * * * /bin/bash /home/awanda/darkosync/deploy.sh >> /home/awanda/darkosync/deploy.log 2>&1'

remote_script = f'''
import subprocess

p = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
lines = [l for l in p.stdout.splitlines() if "deploy.sh" not in l and l.strip()]
lines.append("{cron_cmd}")
new_cron = "\\n".join(lines) + "\\n"
subprocess.run(["crontab", "-"], input=new_cron, text=True, check=True)
print("--- VERIFY CRONTAB ---")
subprocess.run(["crontab", "-l"])
'''

p = subprocess.Popen(
    ["ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem", "-p", "8822", "-o", "StrictHostKeyChecking=no", "awanda@94.237.69.119", "python3"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8'
)
out, err = p.communicate(input=remote_script)
print(out)
if err:
    print("Stderr:", err)
