import psycopg2

conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()

ssi_id = '1782782427132'

# Old query
cur.execute("SELECT count(*) FROM sch_sync.data_warehouse_pipelines WHERE source_connection_id = %s", (ssi_id,))
old_cnt = cur.fetchone()[0]

# New query checking both source_connection_id and source_connection_ids
cur.execute("""
    SELECT count(*) FROM sch_sync.data_warehouse_pipelines 
    WHERE source_connection_id = %s 
       OR %s = ANY(string_to_array(COALESCE(source_connection_ids, ''), ','))
""", (ssi_id, ssi_id))
new_cnt = cur.fetchone()[0]

print(f"Old count for SSI: {old_cnt}")
print(f"New count for SSI (including multi-source pipelines): {new_cnt}")

# Check which pipelines were missed:
cur.execute("""
    SELECT deploy_id, target_table 
    FROM sch_sync.data_warehouse_pipelines 
    WHERE source_connection_id <> %s 
      AND %s = ANY(string_to_array(COALESCE(source_connection_ids, ''), ','))
""", (ssi_id, ssi_id))
missed = cur.fetchall()
print(f"Pipelines that would be LOST for SSI under old logic ({len(missed)}):")
for m in missed:
    print(f"  - {m[1]} (deploy_id: {m[0]})")
