import urllib.request
import base64
import json

CH_URL = 'http://127.0.0.1:8123/'
CH_AUTH = "Basic " + base64.b64encode(b"default:click!EnergyData@202608").decode("utf-8")

def run_ch(query):
    req = urllib.request.Request(CH_URL, data=query.encode('utf-8'), method="POST")
    req.add_header("Authorization", CH_AUTH)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.read().decode('utf-8').strip()
    except Exception as e:
        return f"CH ERROR: {e}"

branches = ['P001', 'P003', 'P011', 'P201', 'P203']
branch_names = {
    'P001': 'SSI',
    'P003': 'MKN',
    'P011': 'BPI',
    'P201': 'MBI',
    'P203': 'MPI'
}

# Get all tables in dw_erp that have version and kode_perusahaan
tables_raw = run_ch("""
    SELECT DISTINCT table 
    FROM system.columns 
    WHERE database = 'dw_erp' 
      AND name = 'version' 
      AND table NOT LIKE 'cdc_%' 
      AND table NOT LIKE 'mv_%' 
      AND table NOT LIKE 'kafka_%'
    ORDER BY table
    FORMAT TSV
""")
tables = [t.strip() for t in tables_raw.split('\n') if t.strip()]

print(f"Found {len(tables)} target tables in dw_erp with 'version' column.\n")

results = []

for tbl in tables:
    has_kp = run_ch(f"SELECT count(*) FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name='kode_perusahaan'")
    if has_kp != '1':
        continue
        
    query = f"""
        SELECT 
            kode_perusahaan,
            count(*),
            countIf(version >= 100000000000000) AS count_huge_version,
            countIf(version < 100000000000000 AND version > 0) AS count_normal_version,
            countIf(version = 0) AS count_zero_version,
            toString(min(version)),
            toString(max(version))
        FROM dw_erp.{tbl}
        GROUP BY kode_perusahaan
        FORMAT TSV
    """
    res = run_ch(query)
    if res and not res.startswith("CH ERROR"):
        for line in res.split('\n'):
            parts = line.split('\t')
            if len(parts) >= 7:
                kp = parts[0]
                tot = int(parts[1]) if parts[1] else 0
                huge = int(parts[2]) if parts[2] else 0
                norm = int(parts[3]) if parts[3] else 0
                zero = int(parts[4]) if parts[4] else 0
                min_v = parts[5]
                max_v = parts[6]
                if huge > 0 and kp in branches:
                    results.append({
                        'table': tbl,
                        'branch': f"{kp} ({branch_names.get(kp, 'Unknown')})",
                        'total': tot,
                        'huge_version_count': huge,
                        'normal_version_count': norm,
                        'zero_version_count': zero,
                        'min_version': min_v,
                        'max_version': max_v
                    })

print("=== TABLES WITH HUGE VERSION (>= 100 Trillion / Epoch Microseconds) ===")
print(f"{'Table':<35} | {'Branch':<12} | {'Total':<10} | {'Huge Ver':<10} | {'Normal Ver':<10} | {'Min Ver':<18} | {'Max Ver':<18}")
print("-" * 125)
for r in results:
    print(f"{r['table']:<35} | {r['branch']:<12} | {r['total']:<10} | {r['huge_version_count']:<10} | {r['normal_version_count']:<10} | {r['min_version']:<18} | {r['max_version']:<18}")

if not results:
    print("No tables found with huge version!")
