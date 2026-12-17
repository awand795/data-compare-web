import json
import subprocess

def run_remote_python(script_content):
    cmd = [
        "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
        "-p", "8822", "-o", "StrictHostKeyChecking=no",
        "awanda@94.237.69.119",
        "python3"
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
    stdout, stderr = p.communicate(input=script_content)
    if p.returncode != 0:
        print("Error:", stderr)
    return stdout

test_script = '''
import urllib.request, json

item_id = "187c8f7e-32f0-430e-afb3-65a2e3d3b428"
get_url = f"http://localhost:8081/api/api-schedulers/{item_id}"

with urllib.request.urlopen(get_url) as resp:
    data = json.loads(resp.read().decode())

print("Current cron:", data.get("cronExpression"))
data["cronExpression"] = "0 30 19 * * *"

put_req = urllib.request.Request(
    get_url,
    data=json.dumps(data).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="PUT"
)

try:
    with urllib.request.urlopen(put_req) as resp:
        res = json.loads(resp.read().decode())
        print("Updated successfully! New cron:", res.get("cronExpression"))
except Exception as e:
    print("Failed to update:", e)
'''

print(run_remote_python(test_script))
