import subprocess

conns = [
    ('SSI', 41648, 'ssidarkoerp', 'dbadmin', 'SsiJakarta'),
    ('MKN', 38689, 'mkndarkoerp', 'dbadmin', 'MknJakarta'),
    ('BPI', 41019, 'bpidarkoerp', 'dbadmin', 'SsiJakarta')
]

query = '''
SELECT 
    slot_name,
    active,
    pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained,
    pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) AS lag
FROM pg_replication_slots
WHERE slot_name LIKE 'slot_%';
'''

for name, port, db, user, pwd in conns:
    print(f"\n--- {name} ---")
    cmd = ['psql', f'postgresql://{user}:{pwd}@127.0.0.1:{port}/{db}', '-t', '-c', query]
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT).decode('utf-8').strip()
        print(out)
    except subprocess.CalledProcessError as e:
        print("Error:", e.output.decode('utf-8').strip())

