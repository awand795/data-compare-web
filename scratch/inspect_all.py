import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

def run_psql(sql):
    escaped_sql = sql.replace('"', '\\"')
    cmd = f'''PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c "{escaped_sql}"'''
    return run_ssh(cmd)[0]

print("=== SCH_SYNC.SCHEDULES COLUMNS ===")
print(run_ssh("""PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c '\d sch_sync.schedules'""")[0])

print("=== SSI SCHEDULE DETAILS ===")
print(run_ssh("""PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -x -c "SELECT * FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b'" """)[0])

print("=== RECENT SCHEDULE RESULTS FOR SSI ===")
print(run_ssh("""PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c "SELECT id, schedule_id, run_time, match_count, different_count, source_only_count, target_only_count, error_message FROM sch_sync.schedule_results WHERE schedule_id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b' ORDER BY run_time DESC LIMIT 5" """)[0])
