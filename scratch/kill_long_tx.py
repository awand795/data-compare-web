import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

# 1. Inspect all long-running transactions (> 5 minutes)
sql_inspect = """
SELECT pid, usename, client_addr, state, now() - xact_start AS xact_age, now() - query_start AS query_age, query 
FROM pg_stat_activity 
WHERE xact_start IS NOT NULL AND pid <> pg_backend_pid()
ORDER BY xact_age DESC;
"""
cmd1 = f"""PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -c "{sql_inspect}" """
stdin, stdout, stderr = ssh.exec_command(cmd1)
print("=== ACTIVE TRANSACTIONS BEFORE KILL ===")
print(stdout.read().decode())

# 2. Terminate the long-running transactions (> 10 minutes)
sql_kill = """
SELECT pid, pg_terminate_backend(pid) as terminated, query 
FROM pg_stat_activity 
WHERE (now() - xact_start) > interval '10 minutes' 
  AND pid <> pg_backend_pid()
  AND usename = 'dbadmin'
  AND query NOT LIKE '%pg_stat_activity%';
"""
cmd2 = f"""PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -c "{sql_kill}" """
stdin, stdout, stderr = ssh.exec_command(cmd2)
print("=== TERMINATION RESULT ===")
print(stdout.read().decode())
print(stderr.read().decode())

# 3. Force checkpoint to recycle WAL
cmd3 = """PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -c "CHECKPOINT;" """
stdin, stdout, stderr = ssh.exec_command(cmd3)
print("=== CHECKPOINT RESULT ===")
print(stdout.read().decode())

# 4. Check replication slots again
sql_slots = """
SELECT 
    slot_name,
    database,
    active,
    active_pid,
    restart_lsn,
    confirmed_flush_lsn,
    pg_current_wal_lsn(),
    pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as restart_diff_pretty,
    pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) as flush_diff_pretty
FROM pg_replication_slots;
"""
cmd4 = f"""PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -c "{sql_slots}" """
stdin, stdout, stderr = ssh.exec_command(cmd4)
print("=== SLOTS AFTER KILL & CHECKPOINT ===")
print(stdout.read().decode())

ssh.close()
