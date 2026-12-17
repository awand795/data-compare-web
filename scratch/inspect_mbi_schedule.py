import subprocess
import json

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

# Get schedule mappings for MBI
cmd = """PGPASSWORD='postgre!PowerData@202608' psql -h 127.0.0.1 -p 8832 -U postgres -d data_setting_sync -t -A -c "
SELECT mappings FROM sch_sync.schedules WHERE id = 'b375519a-9490-4e04-9bf9-e34bacea4480';
" """
mappings_raw, _ = run_ssh(cmd)
with open("scratch/mbi_mappings.json", "w", encoding="utf-8") as f:
    f.write(mappings_raw)
print("Saved scratch/mbi_mappings.json, size:", len(mappings_raw))

# Parse mappings
mappings = json.loads(mappings_raw)
for m in mappings:
    src_q = m.get("customQuerySource", "")
    tgt_q = m.get("customQueryTarget", "")
    print(f"ID: {m.get('id')}")
    # filter lines mentioning the 4 tables
    for line in src_q.split("\n"):
        if any(x in line for x in ['PEMINDAHAN', 'PENJUALAN-DETAIL', 'HARGA-POKOK-TRAN']):
            print("SRC:", line)
    for line in tgt_q.split("\n"):
        if any(x in line for x in ['PEMINDAHAN', 'PENJUALAN-DETAIL', 'HARGA-POKOK-TRAN']):
            print("TGT:", line)
