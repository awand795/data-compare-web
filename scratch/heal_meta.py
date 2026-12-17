import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(
    '94.237.69.119',
    port=8822,
    username='awanda',
    key_filename='D:/my-project/Project Backendless/dashboard db compare custom/ssh-keys/awanda.pem'
)

# Consolidate source_connection_ids across all rows with the same target_table
heal_sql = """
WITH distinct_sources AS (
    SELECT 
        target_table,
        string_agg(DISTINCT src_id, ',') AS merged_source_ids
    FROM (
        SELECT 
            target_table,
            unnest(string_to_array(
                concat_ws(',', 
                    NULLIF(source_connection_id, ''), 
                    NULLIF(source_connection_ids, '')
                ), 
                ','
            )) AS src_id
        FROM sch_sync.data_warehouse_pipelines
    ) sub
    WHERE src_id IS NOT NULL AND src_id <> ''
    GROUP BY target_table
)
UPDATE sch_sync.data_warehouse_pipelines p
SET source_connection_ids = d.merged_source_ids
FROM distinct_sources d
WHERE p.target_table = d.target_table
  AND (p.source_connection_ids IS NULL OR p.source_connection_ids <> d.merged_source_ids);
"""

cmd = f"""PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c "{heal_sql}" """
stdin, stdout, stderr = ssh.exec_command(cmd)
print("HEAL RESULT:")
print(stdout.read().decode())
print(stderr.read().decode())

# Check how many now have empty source_connection_ids
check_cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -c "
SELECT count(*) FROM sch_sync.data_warehouse_pipelines WHERE source_connection_ids IS NULL OR source_connection_ids = '';
" """
stdin, stdout, stderr = ssh.exec_command(check_cmd)
print("REMAINING EMPTY:")
print(stdout.read().decode())

ssh.close()
