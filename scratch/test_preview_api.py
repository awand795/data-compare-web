import subprocess

code = '''
import urllib.request, json

payload = {
    "connectionId": "1787879203550",
    "sqlQuery": "SELECT kode_notifikasi, kode_cabang, no_tran, user_id, user_name, user_hp, pesan FROM sch_sync.v_test_notifikasi WHERE 1=1",
    "templateMessage": "{{pesan}}"
}

req = urllib.request.Request(
    "http://127.0.0.1:8081/api/telegram/preview",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    res = urllib.request.urlopen(req)
    data = json.loads(res.read())
    print("PREVIEW RESULT:")
    print(json.dumps(data, indent=2))
except Exception as e:
    print("PREVIEW ERROR:", e)
'''

cmd = [
    "ssh", "-i", "ssh-keys/awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)
