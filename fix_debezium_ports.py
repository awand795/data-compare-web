import urllib.request
import urllib.parse
import json
import psycopg2
import re

def java_string_hashcode(s):
    h = 0
    for c in s:
        h = (31 * h + ord(c)) & 0xFFFFFFFF
    return ((h + 0x80000000) & 0xFFFFFFFF) - 0x80000000

def get_deterministic_port(conn_id):
    return 33000 + (abs(java_string_hashcode(str(conn_id))) % 10000)

print('Connecting to DB...')
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute('SELECT id, name FROM sch_sync.connections WHERE use_ssh = true')
connections = cur.fetchall()

conn_map = {}
for cid, name in connections:
    cbase = re.sub(r'[^a-zA-Z0-9_]', '_', name).lower()
    conn_map[cbase] = cid

print('Fetching Connectors...')
req = urllib.request.Request('http://localhost:8083/connectors')
with urllib.request.urlopen(req) as response:
    connectors = json.loads(response.read().decode('utf-8'))

for c in connectors:
    if c.startswith('source-') and c.endswith('-shared'):
        base_name = c[7:-7]
        if base_name in conn_map:
            cid = conn_map[base_name]
            correct_port = str(get_deterministic_port(cid))
            
            req = urllib.request.Request('http://localhost:8083/connectors/' + c + '/config')
            with urllib.request.urlopen(req) as response:
                cfg = json.loads(response.read().decode('utf-8'))
            
            old_port = cfg.get('database.port')
            if old_port != correct_port:
                print('Updating ' + c + ' port from ' + str(old_port) + ' to ' + correct_port)
                cfg['database.port'] = correct_port
                
                put_req = urllib.request.Request('http://localhost:8083/connectors/' + c + '/config', data=json.dumps(cfg).encode('utf-8'), method='PUT')
                put_req.add_header('Content-Type', 'application/json')
                with urllib.request.urlopen(put_req) as put_res:
                    print('  -> Response Code: ' + str(put_res.status))
            else:
                print(c + ' is already correct on port ' + correct_port)
