import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

print("Current crontab:")
try:
    print(subprocess.check_output("crontab -l", shell=True, text=True))
except Exception as e:
    print(e)

print("\nLast 20 lines of deploy.log:")
try:
    print(subprocess.check_output("tail -n 20 /home/awanda/darkosync/deploy.log", shell=True, text=True))
except Exception as e:
    print(e)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
with open("scratch/crontab_out.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
print("Saved to scratch/crontab_out.txt")
print(res.stdout[:1000])
