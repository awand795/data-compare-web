import psycopg2
import requests
import json
import base64
import re

def decode_pwd(p):
    if not p: return ""
    try: return base64.b64decode(p).decode('utf-8')
    except Exception: return p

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

tunnel_ports = {
    'SSI': ('1782782427132', 41648),
    'MKN': ('1783347507839', 38689),
    'BPI': ('1785482651675', 41019),
    'MBI': ('1781690258984', 35190),
    'MPI': ('1788509687700', 38270),
}

branch_codes = {
    'SSI': 'P001',
    'MKN': 'P003',
    'BPI': 'P011',
    'MBI': 'P201',
    'MPI': 'P203',
}

def run_ch(query):
    query_clean = query.strip().rstrip(';')
    r = requests.post(
        "http://127.0.0.1:8123/",
        params={"user": "default", "password": "click!EnergyData@202608", "database": "dw_erp"},
        data=(query_clean + " FORMAT TSV").encode('utf-8')
    )
    if r.status_code != 200:
        return f"CH ERROR: {r.text}"
    return r.text.strip()

def split_union_all(query):
    # Split by UNION ALL case-insensitive
    parts = re.split(r'\bUNION\s+ALL\b', query, flags=re.IGNORECASE)
    items = {}
    for p in parts:
        p_clean = p.strip().rstrip(';')
        if not p_clean:
            continue
        # Extract kode_data: SELECT 'XXX' AS kode_data ...
        m = re.search(r"SELECT\s+'([^']+)'\s+AS\s+kode_data", p_clean, flags=re.IGNORECASE)
        if m:
            kd = m.group(1)
            items[kd] = p_clean
    return items

all_differences = []

for branch, sid in schedules.items():
    print(f"\n{'='*40} Scanning {branch} ({branch_codes[branch]}) {'='*40}")
    cid, port = tunnel_ports[branch]
    bcode = branch_codes[branch]
    cinfo = conns_info.get(cid)
    if not cinfo:
        print(f"Connection info not found for {branch}")
        continue
    
    # Connect to PG
    try:
        pg = psycopg2.connect(
            host="127.0.0.1", port=port,
            user=cinfo['username'], password=cinfo['password'],
            dbname=cinfo['dbname'], connect_timeout=5
        )
    except Exception as e:
        print(f"Cannot connect to Postgres {branch}: {e}")
        continue
    
    # Get schedule mapping
    meta_cur.execute("SELECT mappings FROM sch_sync.schedules WHERE id = %s", (sid,))
    m_raw = meta_cur.fetchone()[0]
    mappings = json.loads(m_raw) if isinstance(m_raw, str) else m_raw
    
    for m in mappings:
        q_src = m.get("customQuerySource")
        q_tgt = m.get("customQueryTarget")
        if not q_src or not q_tgt:
            continue
        
        src_dict = split_union_all(q_src)
        tgt_dict = split_union_all(q_tgt)
        
        all_kds = sorted(set(list(src_dict.keys()) + list(tgt_dict.keys())))
        
        cur = pg.cursor()
        branch_diffs = 0
        total_checked = 0
        
        for kd in all_kds:
            if 'PEGAWAI-HR' in kd:
                # Per user explicit instruction: skip ms_pegawai_hr
                continue
            
            s_sql = src_dict.get(kd)
            t_sql = tgt_dict.get(kd)
            
            if not s_sql or not t_sql:
                continue
            
            total_checked += 1
            # Run PG
            s_val = None
            try:
                cur.execute(s_sql)
                row = cur.fetchone()
                if row:
                    s_val = row[1]
            except Exception as e:
                pg.rollback()
                s_val = f"PG_ERR"

            # Run CH
            t_val = None
            ch_res = run_ch(t_sql)
            if ch_res.startswith("CH ERROR"):
                t_val = f"CH_ERR"
            else:
                parts = ch_res.split('\t')
                if len(parts) >= 2:
                    try:
                        t_val = int(parts[1])
                    except:
                        t_val = parts[1]
                else:
                    t_val = 0

            if isinstance(s_val, int) and isinstance(t_val, int):
                diff = t_val - s_val
                if diff != 0:
                    branch_diffs += 1
                    # Extract target view/table name to check version distribution
                    vm = re.search(r"FROM\s+([a-zA-Z0-9_]+)", t_sql, flags=re.IGNORECASE)
                    view_name = vm.group(1) if vm else ""
                    base_table = view_name.replace("v_", "") if view_name.startswith("v_") else view_name
                    
                    # Check version distribution in CH base table
                    ver_query = f"""
                        SELECT 
                            countIf(version >= 100000000000000) AS huge_ver,
                            countIf(version < 100000000000000 AND version > 0) AS normal_ver,
                            countIf(version = 0) AS zero_ver
                        FROM dw_erp.{base_table}
                        WHERE kode_perusahaan = '{bcode}'
                        FORMAT TSV
                    """
                    ver_res = run_ch(ver_query)
                    ver_info = ver_res.replace('\t', '/') if not ver_res.startswith("CH ERROR") else "ERR"

                    print(f"  DIFFERENT -> {kd:<35} | SRC: {s_val:<8} | TGT: {t_val:<8} | Diff: {diff:+6d} | Ver (Huge/Norm/0): {ver_info}")
                    all_differences.append({
                        'branch': branch,
                        'bcode': bcode,
                        'kode_data': kd,
                        'src': s_val,
                        'tgt': t_val,
                        'diff': diff,
                        'base_table': base_table,
                        'ver_info': ver_info
                    })
        
        cur.close()
        if branch_diffs == 0:
            print(f"  ALL MATCH ({total_checked} tables checked)!")

    pg.close()

meta_cur.close()
meta_conn.close()

print("\n" + "="*110)
print(f"SUMMARY OF ALL DIFFERENCES ACROSS ALL 5 BRANCHES (Total: {len(all_differences)})")
print("="*110)
print(f"{'Branch':<6} | {'Kode Data':<35} | {'SRC':<10} | {'TGT':<10} | {'Diff':<8} | {'Huge/Norm/0 Ver'}")
print("-" * 110)
for d in all_differences:
    print(f"{d['branch']:<6} | {d['kode_data']:<35} | {d['src']:<10} | {d['tgt']:<10} | {d['diff']:+8d} | {d['ver_info']}")
print("="*110)
