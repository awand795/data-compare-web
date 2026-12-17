import psycopg2, json

conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()

cur.execute("""
    SELECT deploy_id, target_table, source_connection_id, source_connection_ids, query, created_at 
    FROM sch_sync.data_warehouse_pipelines 
    WHERE target_table ILIKE '%stp_serial%' OR query ILIKE '%stp_serial%'
""")
cols = [desc[0] for desc in cur.description]
rows = cur.fetchall()

print(f"Found {len(rows)} pipelines for stp_serial:")
for r in rows:
    d = dict(zip(cols, r))
    print(f"\n--- Pipeline: {d['target_table']} (deploy_id: {d['deploy_id']}, created_at: {d['created_at']}) ---")
    print(f"  source_connection_id: {d['source_connection_id']}")
    print(f"  source_connection_ids: {d['source_connection_ids']}")
    print(f"  query: {d['query']}")

# Check connections table to map IDs to names
cur.execute("SELECT id, name, type, host, database FROM sch_sync.connections")
print("\n--- Available Connections in System ---")
for c in cur.fetchall():
    print(f"  ID: {c[0]} | Name: {c[1]} | DB: {c[4]} | Host: {c[3]}")
