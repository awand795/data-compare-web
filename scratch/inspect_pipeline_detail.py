import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("--- PIPELINES ---")
sql = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "
SELECT deploy_id, target_table, source_connection_id, source_connection_ids, query
FROM sch_sync.data_warehouse_pipelines
WHERE target_table IN ('ms_langganan', 'ms_pegawai_hr', 'ms_pegawai', 'ms_pegawai_hr_periode')
ORDER BY target_table;
" """
out, _ = run_ssh(sql)
for line in out.strip().split("\n"):
    parts = line.split("|")
    if len(parts) >= 5:
        print(f"DEPLOY: {parts[0]} | TABLE: {parts[1]} | SRC_CONN: {parts[2]} | SRC_CONNS: {parts[3]}")
        print(f"QUERY:\n{parts[4]}\n" + "-"*50)

print("\n--- SCHEDULE CONFIG ---")
sql2 = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -x -c "
SELECT id, name, source_connection_id, target_connection_id, template_id, source_table, target_table, source_query, target_query, compare_mode
FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b';
" """
out2, _ = run_ssh(sql2)
print(out2)
