import subprocess

def run_ch(q):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", q], capture_output=True, text=True)
    return p.stdout.strip()

print(run_ch("""
SELECT table, name, type 
FROM system.columns 
WHERE database = 'dw_erp' 
  AND (type = 'Nullable(DateTime64(3))' OR type = 'DateTime64(3)')
  AND table NOT LIKE '.inner%'
ORDER BY table, name;
"""))
