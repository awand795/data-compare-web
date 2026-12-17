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

print("=== RECENT SCHEDULE RESULTS WITH DIFFERENT ===")
cur.execute("""
    SELECT sr.id, s.name, s.group_name, sr.run_time, sr.match_count, sr.different_count, sr.source_only_count, sr.target_only_count
    FROM sch_sync.schedule_results sr
    JOIN sch_sync.schedules s ON sr.schedule_id = s.id
    WHERE sr.different_count > 0 OR sr.source_only_count > 0 OR sr.target_only_count > 0
    ORDER BY sr.run_time DESC
    LIMIT 20
""")
for r in cur.fetchall():
    print(r)

print("\n=== RECENT RESULT ROWS FOR MBI / MPI / PEGAWAI / LANGGANAN / BARANG ===")
cur.execute("""
    SELECT srr.id, s.name, srr.table_name, srr.row_key, srr.status, srr.data_json
    FROM sch_sync.schedule_result_rows srr
    JOIN sch_sync.schedule_results sr ON srr.result_id = sr.id
    JOIN sch_sync.schedules s ON sr.schedule_id = s.id
    WHERE srr.table_name ILIKE '%PEGAWAI%' OR srr.table_name ILIKE '%LANGGANAN%' OR srr.table_name ILIKE '%BARANG%'
       OR s.name ILIKE '%MBI%' OR s.name ILIKE '%MPI%'
    ORDER BY srr.id DESC
    LIMIT 30
""")
for r in cur.fetchall():
    print(r[0], r[1], r[2], r[3], r[4], str(r[5])[:150])

print("\n=== SCHEDULE DETAILS FOR MBI & MPI ===")
cur.execute("""
    SELECT s.id, s.name, s.group_name, s.source_connection_id, s.target_connection_id, 
           s.source_table, s.target_table, s.custom_query_source, s.custom_query_target, s.mappings
    FROM sch_sync.schedules s
    WHERE s.name ILIKE '%MBI%' OR s.name ILIKE '%MPI%'
       OR s.source_table ILIKE '%PEGAWAI%' OR s.target_table ILIKE '%PEGAWAI%'
       OR s.source_table ILIKE '%LANGGANAN%' OR s.source_table ILIKE '%BARANG%'
""")
for r in cur.fetchall():
    print("--------------------------------------------------")
    print("ID:", r[0])
    print("Name:", r[1])
    print("Group:", r[2])
    print("Src Conn:", r[3], "Tgt Conn:", r[4])
    print("Src Table:", r[5], "Tgt Table:", r[6])
    print("Src Query:", r[7])
    print("Tgt Query:", r[8])
    print("Mappings:", r[9])
