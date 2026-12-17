import psycopg2
import requests
import json
import base64

def decode_pwd(p):
    if not p: return ""
    try: return base64.b64decode(p).decode('utf-8')
    except Exception: return p

# 1. Connect to meta database
meta_conn = psycopg2.connect(
    host="127.0.0.1", port=8832, 
    user="postgres", password="postgre!PowerData@202608", 
    dbname="data_setting_sync"
)
meta_cur = meta_conn.cursor()

# Get connections
meta_cur.execute("SELECT id, name, database_name, username, password FROM sch_sync.connections")
conns_info = {
    str(cid): {"name": name, "dbname": dbname, "username": uname, "password": decode_pwd(pwd)}
    for cid, name, dbname, uname, pwd in meta_cur.fetchall()
}

schedules = {
    'SSI': '2a0013f1-c867-4a5c-8684-0e32b6227f0b',
    'MKN': '29d4a1ba-9591-4cd1-a1b7-30ce3ad56178',
    'BPI': 'd8f864c1-1bd1-406d-9372-e4918d402fdd',
    'MBI': 'b375519a-9490-4e04-9bf9-e34bacea4480',
    'MPI': 'ca35ea70-4047-44b1-97e3-2371698762eb'
}

schedules = {
    'SSI': '2a0013f1-c867-4a5c-8684-0e32b6227f0b',
    'MKN': '29d4a1ba-9591-4cd1-a1b7-30ce3ad56178',
    'BPI': 'd8f864c1-1bd1-406d-9372-e4918d402fdd',
    'MBI': 'b375519a-9490-4e04-9bf9-e34bacea4480',
    'MPI': 'ca35ea70-4047-44b1-97e3-2371698762eb'
}

import json

meta_cur.execute("""
    SELECT name, mappings FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b'
""")
name, mappings_raw = meta_cur.fetchone()
print("Schedule:", name)
mappings = json.loads(mappings_raw) if isinstance(mappings_raw, str) else mappings_raw
print(f"Number of mappings: {len(mappings)}")
for m in mappings:
    print("\n--- Mapping ---")
    print("Source Table:", m.get("sourceTable"))
    print("Target Table:", m.get("targetTable"))
    print("Query Source:\n", m.get("customQuerySource"))
    print("Query Target:\n", m.get("customQueryTarget"))

meta_cur.close()
meta_conn.close()
exit(0)

meta_cur.close()
meta_conn.close()
exit(0)

meta_cur.close()
meta_conn.close()

# Tunnel ports on the server
tunnel_ports = {
    "P201": ("1781690258984", 35190),  # MBI
    "P011": ("1785482651675", 41019),  # BPI
    "P001": ("1782782427132", 41648),  # SSI
    "P203": ("1788509687700", 38270),  # MPI
    "P003": ("1783347507839", 38689),  # MKN
}

cid_to_branch = {cid: bcode for bcode, (cid, port) in tunnel_ports.items()}

# Open connections to Postgres
pg_conns = {}
for bcode, (cid, port) in tunnel_ports.items():
    if cid in conns_info:
        info = conns_info[cid]
        try:
            pg_conns[bcode] = psycopg2.connect(
                host="127.0.0.1", port=port,
                user=info['username'], password=info['password'],
                dbname=info['dbname'], connect_timeout=5
            )
            print(f"[OK] Connected to Postgres {bcode} ({info['name']}) on port {port}")
        except Exception as e:
            print(f"[ERR] Failed connecting to Postgres {bcode}: {e}")

def run_ch(query):
    r = requests.post(
        "http://127.0.0.1:8123/",
        params={"user": "default", "password": "click!EnergyData@202608"},
        data=query.encode('utf-8')
    )
    if r.status_code != 200:
        return f"CH ERROR: {r.text}"
    return r.text.strip()

print(f"\nTotal pipelines configured: {len(pipelines)}")

# Check each pipeline for the 5 target branches
results = []
for pid, pname, scid, tcid, src_tbl, tgt_tbl in pipelines:
    scid = str(scid)
    if scid not in cid_to_branch:
        continue
    
    bcode = cid_to_branch[scid]
    pg = pg_conns.get(bcode)
    if not pg:
        continue
    
    # 1. Get Source Count from Postgres
    # Strip schema if any
    src_clean = src_tbl.split('.')[-1].strip('"')
    src_cnt = -1
    try:
        cur = pg.cursor()
        # Find schema
        cur.execute(f"SELECT table_schema FROM information_schema.tables WHERE table_name = '{src_clean}' LIMIT 1")
        sch_res = cur.fetchone()
        sch = sch_res[0] if sch_res else 'public'
        cur.execute(f'SELECT count(*) FROM "{sch}"."{src_clean}"')
        src_cnt = cur.fetchone()[0]
        cur.close()
    except Exception as e:
        pg.rollback()
        src_cnt = f"ERR: {e}"

    # 2. Get Target Count from ClickHouse
    tgt_clean = tgt_tbl.split('.')[-1].strip('`')
    ch_query = f"""
        SELECT 
            count(*),
            countIf(version >= 100000000000000) AS huge_ver,
            countIf(version < 100000000000000 AND version > 0) AS normal_ver,
            countIf(version = 0) AS zero_ver
        FROM dw_erp.{tgt_clean} FINAL
        WHERE kode_perusahaan = '{bcode}'
        FORMAT TSV
    """
    ch_res = run_ch(ch_query)
    tgt_cnt = -1
    huge_cnt = 0
    normal_cnt = 0
    zero_cnt = 0
    if not ch_res.startswith("CH ERROR") and ch_res:
        parts = ch_res.split('\t')
        if len(parts) >= 4:
            tgt_cnt = int(parts[0])
            huge_cnt = int(parts[1])
            normal_cnt = int(parts[2])
            zero_cnt = int(parts[3])
    else:
        tgt_cnt = ch_res

    status = "MATCH"
    diff = 0
    if isinstance(src_cnt, int) and isinstance(tgt_cnt, int):
        diff = tgt_cnt - src_cnt
        if diff != 0:
            status = f"DIFF ({diff:+d})"
    else:
        status = "ERROR"

    results.append({
        'pipeline': pname,
        'branch': bcode,
        'src_table': src_clean,
        'tgt_table': tgt_clean,
        'src_cnt': src_cnt,
        'tgt_cnt': tgt_cnt,
        'diff': diff,
        'status': status,
        'huge_ver': huge_cnt,
        'normal_ver': normal_cnt,
        'zero_ver': zero_cnt
    })

print("\n" + "="*120)
print(f"{'Branch':<6} | {'Target Table':<30} | {'Src Count':<12} | {'Tgt Count':<12} | {'Status':<15} | {'Huge Ver':<10} | {'Normal Ver':<10}")
print("="*120)

diff_count = 0
for r in sorted(results, key=lambda x: (x['branch'], x['tgt_table'])):
    if r['status'] != 'MATCH':
        diff_count += 1
        print(f"--> {r['branch']:<4} | {r['tgt_table']:<30} | {str(r['src_cnt']):<12} | {str(r['tgt_cnt']):<12} | {r['status']:<15} | {r['huge_ver']:<10} | {r['normal_ver']:<10}")
    else:
        print(f"    {r['branch']:<4} | {r['tgt_table']:<30} | {str(r['src_cnt']):<12} | {str(r['tgt_cnt']):<12} | {r['status']:<15} | {r['huge_ver']:<10} | {r['normal_ver']:<10}")

print("="*120)
print(f"Total checked: {len(results)} pipelines across SSI, MKN, BPI, MBI, MPI. Differing tables: {diff_count}")

for pg in pg_conns.values():
    pg.close()
