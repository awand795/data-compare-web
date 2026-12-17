import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2, subprocess, json, time

print("=== 1. TEST PG CONNECT ON SERVER ===")
try:
    c1 = psycopg2.connect(host='127.0.0.1', port=35190, dbname='mbidarkopos', user='dbadmin', password='PosMedan', connect_timeout=5)
    cur1 = c1.cursor()
    cur1.execute("SELECT current_database(), now();")
    print("MBI PG Connection (35190) -> SUCCESS:", cur1.fetchone())
    c1.close()
except Exception as e:
    print("MBI PG Connection (35190) -> FAILED:", e)

try:
    c2 = psycopg2.connect(host='127.0.0.1', port=38270, dbname='tpidarkopos', user='dbadmin', password='PosMedan', connect_timeout=5)
    cur2 = c2.cursor()
    cur2.execute("SELECT current_database(), now();")
    print("MPI PG Connection (38270) -> SUCCESS:", cur2.fetchone())
    c2.close()
except Exception as e:
    print("MPI PG Connection (38270) -> FAILED:", e)

print("\n=== 2. CHECK DEBEZIUM CONNECTOR STATUS ===")
time.sleep(2)
for conn in ['source-p201_mbi_erp_pos-shared', 'source-p203_mpi_erp_pos-shared']:
    st = subprocess.check_output(f"curl -s http://127.0.0.1:8083/connectors/{conn}/status", shell=True, text=True)
    d = json.loads(st)
    print(f"{conn}: connector={d['connector']['state']}, task={d['tasks'][0]['state']}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
