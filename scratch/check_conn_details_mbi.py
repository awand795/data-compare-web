import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import psycopg2

conn_meta = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
cur_meta = conn_meta.cursor()

cur_meta.execute("""
    SELECT column_name FROM information_schema.columns 
    WHERE table_schema='sch_sync' AND table_name='connections';
""")
cols = [r[0] for r in cur_meta.fetchall()]

cur_meta.execute("""
    SELECT * FROM sch_sync.connections 
    WHERE id IN ('1781690258984', '1788509687700');
""")
for r in cur_meta.fetchall():
    d = dict(zip(cols, r))
    # mask sensitive
    if d.get('password'): d['password'] = '***'
    if d.get('ssh_password'): d['ssh_password'] = '***'
    if d.get('ssh_key_file'): d['ssh_key_file'] = f"Key len: {len(d['ssh_key_file'])}"
    print("="*50)
    print(f"Connection: {d.get('name')} (ID: {d.get('id')})")
    for k, v in sorted(d.items()):
        if any(s in k for s in ['ssh', 'host', 'port', 'user']):
            print(f"  {k}: {v}")
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
