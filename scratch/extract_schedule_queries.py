import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "SELECT custom_query_source FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b';" """
src_q, _ = run_ssh(cmd)
with open("scratch/ssi_source_query.sql", "w", encoding="utf-8") as f:
    f.write(src_q)
print("Wrote scratch/ssi_source_query.sql (length: %d)" % len(src_q))

cmd2 = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "SELECT custom_query_target FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b';" """
tgt_q, _ = run_ssh(cmd2)
with open("scratch/ssi_target_query.sql", "w", encoding="utf-8") as f:
    f.write(tgt_q)
print("Wrote scratch/ssi_target_query.sql (length: %d)" % len(tgt_q))

cmd3 = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "SELECT mappings FROM sch_sync.schedules WHERE id = '2a0013f1-c867-4a5c-8684-0e32b6227f0b';" """
mappings, _ = run_ssh(cmd3)
with open("scratch/ssi_mappings.json", "w", encoding="utf-8") as f:
    f.write(mappings)
print("Wrote scratch/ssi_mappings.json (length: %d)" % len(mappings))
