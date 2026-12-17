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

# Find schedules for SSI
cur.execute("""
    SELECT id, name, source_connection_id, target_connection_id, mappings
    FROM sch_sync.schedules
    WHERE name ILIKE '%SSI%'
""")
schedules = cur.fetchall()

print(f"Found {len(schedules)} schedules for SSI:")
for s_id, s_name, src_conn_id, tgt_conn_id, mappings in schedules:
    print(f"\n=======================================================")
    print(f"Schedule: {s_name} (ID: {s_id})")
    print(f"Src Conn: {src_conn_id}, Tgt Conn: {tgt_conn_id}")
    
    # Get connections
    cur.execute("SELECT id, name, type, host, port, database_name, use_ssh, ssh_host, ssh_port, ssh_username FROM sch_sync.connections WHERE id IN (%s, %s)", (src_conn_id, tgt_conn_id))
    for c in cur.fetchall():
        print(f"  Conn: {c[1]} ({c[2]}) -> host={c[3]}:{c[4]}, db={c[5]}, use_ssh={c[6]}")

    if mappings:
        try:
            m_list = json.loads(mappings)
            for m in m_list:
                src_q = m.get('customQuerySource', '')
                tgt_q = m.get('customQueryTarget', '')
                print("\n--- Matching Queries in Mappings ---")
                for line in src_q.split('\n'):
                    if any(k in line for k in ['TR-PENJUALAN', 'TR-SPB']):
                        print("SRC:", line)
                for line in tgt_q.split('\n'):
                    if any(k in line for k in ['TR-PENJUALAN', 'TR-SPB']):
                        print("TGT:", line)
        except Exception as e:
            print("Error parsing mappings:", e)
