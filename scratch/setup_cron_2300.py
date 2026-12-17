import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'C:/Users/awand/Downloads/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True)
    return res.stdout.strip(), res.stderr.strip()

print("=== CURRENT SERVER TIME ===")
time_out, _ = run_ssh("date")
print("Server Date/Time:", time_out)

print("\n=== CURRENT CRONTAB ===")
out, err = run_ssh("crontab -l 2>/dev/null")
print(out if out else "(No active crontab)")

# Ensure deploy.sh is executable
run_ssh("chmod +x /home/awanda/darkosync/deploy.sh")

# Set cron for deploy.sh at 23:00 (every day at 23:00)
cron_line = "0 23 * * * cd /home/awanda/darkosync && ./deploy.sh >> /home/awanda/darkosync/deploy_cron.log 2>&1"
update_cmd = f"(crontab -l 2>/dev/null | grep -v 'deploy.sh'; echo '{cron_line}') | crontab -"
out2, err2 = run_ssh(update_cmd)
if err2:
    print("UPDATE ERR:", err2)

print("\n=== UPDATED CRONTAB ===")
out3, err3 = run_ssh("crontab -l")
print(out3)
