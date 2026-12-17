import psycopg2
import json

DB_HOST = "war.darkosuite.com"
DB_PORT = 8832
DB_NAME = "data_setting_sync"
DB_USER = "postgres"
DB_PASSWORD = "dataAnalyticW2024"

conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD)
cur = conn.cursor()

# Get all pipelines ordered by deploy_id DESC so we keep the newest one for each table
cur.execute("SELECT deploy_id, target_table FROM sch_sync.data_warehouse_pipelines ORDER BY deploy_id DESC")
rows = cur.fetchall()

tables_seen = set()
duplicates = []
duplicates_names = []

for row in rows:
    deploy_id = row[0]
    tgt_table = row[1]
    
    if tgt_table in tables_seen:
        duplicates.append(deploy_id)
        duplicates_names.append(tgt_table)
    else:
        tables_seen.add(tgt_table)

print(f"Found {len(duplicates)} duplicates out of {len(rows)} pipelines")

if duplicates:
    print("Deleting duplicates for tables:", duplicates_names)
    cur.execute("DELETE FROM sch_sync.data_warehouse_pipelines WHERE deploy_id = ANY(%s)", (duplicates,))
    conn.commit()

cur.close()
conn.close()
