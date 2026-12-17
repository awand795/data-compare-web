import psycopg2
import urllib.request
import json

# 1. Check connections table for SSH tunnel settings
conn = psycopg2.connect(
    host='127.0.0.1',
    port=8832,
    user='postgres',
    password='postgre!PowerData@202608',
    dbname='data_setting_sync'
)
cur = conn.cursor()
cur.execute("""
    SELECT id, name, host, port, database_name, use_ssh, ssh_host, ssh_port, ssh_username, ssh_key_file
    FROM sch_sync.connections
    WHERE id IN ('1781690258984', '1788509687700')
""")
print("=== CONNECTIONS SSH SETTINGS ===")
for r in cur.fetchall():
    print(r)

# 2. Check source connector config for P201 and P203
print("\n=== SOURCE CONNECTORS CONFIG ===")
for c_name in ['source-p201_mbi_erp_pos-shared', 'source-p203_mpi_erp_pos-shared']:
    try:
        req = urllib.request.Request(f"http://127.0.0.1:8083/connectors/{c_name}/config")
        with urllib.request.urlopen(req) as resp:
            cfg = json.loads(resp.read().decode('utf-8'))
            print(f"\n--- {c_name} ---")
            print("Hostname:", cfg.get('database.hostname'))
            print("Port:", cfg.get('database.port'))
            print("DB:", cfg.get('database.dbname'))
            print("table.include.list:")
            inc = cfg.get('table.include.list', '')
            print("Has mhs_pegawai_hr?", 'mhs_pegawai_hr' in inc)
            print("Has mhs_langganan?", 'mhs_langganan' in inc)
            print("Has mhs_barang?", 'mhs_barang' in inc)
            # Find all tables matching pegawai, langganan, barang
            matches = [t for t in inc.split(',') if any(k in t for k in ['pegawai', 'langganan', 'barang'])]
            print("Matched tables in include.list:", matches)
            
        # Check connector status
        req_st = urllib.request.Request(f"http://127.0.0.1:8083/connectors/{c_name}/status")
        with urllib.request.urlopen(req_st) as resp_st:
            st = json.loads(resp_st.read().decode('utf-8'))
            print("Connector state:", st.get('connector', {}).get('state'))
            print("Tasks states:", [t.get('state') for t in st.get('tasks', [])])
            for t in st.get('tasks', []):
                if t.get('state') == 'FAILED':
                    print("Task trace:", t.get('trace'))
    except Exception as e:
        print(f"Error checking {c_name}: {e}")

# 3. Check sink connector status for ms_pegawai_hr
print("\n=== SINK CONNECTORS STATUS FOR ms_pegawai_hr ===")
for s_name in ['sink-clickhouse-ms_pegawai_hr-1787123493291', 'sink-clickhouse-ms_pegawai_hr-1787123493292']:
    try:
        req_st = urllib.request.Request(f"http://127.0.0.1:8083/connectors/{s_name}/status")
        with urllib.request.urlopen(req_st) as resp_st:
            st = json.loads(resp_st.read().decode('utf-8'))
            print(f"\n--- {s_name} ---")
            print("Connector state:", st.get('connector', {}).get('state'))
            print("Tasks:", [f"task {t.get('id')}: {t.get('state')}" for t in st.get('tasks', [])])
            for t in st.get('tasks', []):
                if t.get('state') == 'FAILED':
                    print("Task trace:", t.get('trace')[:500])
    except Exception as e:
        print(f"Error checking {s_name}: {e}")
