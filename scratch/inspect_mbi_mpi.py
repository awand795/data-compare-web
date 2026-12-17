import psycopg2
import json

conn = psycopg2.connect(
    host='127.0.0.1',
    port=8832,
    user='postgres',
    password='postgre!PowerData@202608',
    dbname='data_setting_sync'
)
cur = conn.cursor()

# Get schedule for MBI and MPI
cur.execute("""
    SELECT id, name, source_connection_id, target_connection_id, mappings
    FROM sch_sync.schedules
    WHERE name ILIKE '%MBI%' OR name ILIKE '%MPI%'
""")
schedules = cur.fetchall()

for s_id, s_name, src_conn_id, tgt_conn_id, mappings in schedules:
    print(f"\n=======================================================")
    print(f"Schedule: {s_name} (ID: {s_id})")
    print(f"Source Conn ID: {src_conn_id}, Target Conn ID: {tgt_conn_id}")
    
    # Get connections
    cur.execute("SELECT id, name, type, host, port, database_name, username, password FROM sch_sync.connections WHERE id IN (%s, %s)", (src_conn_id, tgt_conn_id))
    conns = {c[0]: {'name': c[1], 'type': c[2], 'host': c[3], 'port': c[4], 'db': c[5], 'user': c[6], 'pass': c[7]} for c in cur.fetchall()}
    print(f"Source Conn: {conns.get(src_conn_id)}")
    print(f"Target Conn: {conns.get(tgt_conn_id)}")
    
    if mappings:
        try:
            m_list = json.loads(mappings)
            for m in m_list:
                src_q = m.get('customQuerySource', '')
                tgt_q = m.get('customQueryTarget', '')
                print("\n--- Relevant Queries from Mappings ---")
                for line in src_q.split('\n'):
                    if any(k in line for k in ['MS-LANGGANAN', 'MS-PEGAWAI-HR', 'MS-BARANG']):
                        print("SRC line:", line)
                for line in tgt_q.split('\n'):
                    if any(k in line for k in ['MS-LANGGANAN', 'MS-PEGAWAI-HR', 'MS-BARANG']):
                        print("TGT line:", line)
        except Exception as e:
            print("Error parsing mappings:", e)
