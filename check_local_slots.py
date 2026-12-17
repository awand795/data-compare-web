import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgre!PowerData%40202608@127.0.0.1:8832/data_setting_sync')
cur = conn.cursor()
cur.execute("SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) FROM pg_replication_slots")
print(cur.fetchall())
