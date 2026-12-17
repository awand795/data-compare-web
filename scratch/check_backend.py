import subprocess, json

code = '''
import urllib.request, json
res = urllib.request.urlopen("http://127.0.0.1:8081/api/connections")
conns = json.loads(res.read())
for c in conns:
    if "dw" in c.get("name", "").lower():
        print(c.get("id"), c.get("name"), c.get("database"))
        
        # Test schemas
        conn_id = c.get("id")
        try:
            s_res = urllib.request.urlopen(f"http://127.0.0.1:8081/api/connections/{conn_id}/schemas")
            schemas = json.loads(s_res.read())
            print(f"  Schemas ({len(schemas)}):", schemas)
            if "sch_sync" in schemas:
                # Test tables/views
                t_res = urllib.request.urlopen(f"http://127.0.0.1:8081/api/connections/{conn_id}/schemas/sch_sync/tables")
                tables = json.loads(t_res.read())
                views = [t for t in tables if "test" in str(t).lower()]
                print("  Matching Views:", views)
        except Exception as e:
            print("  Err loading schemas:", e)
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
