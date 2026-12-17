import subprocess
import json

# Define the exact mapping
schedule_map = {
    # SSI
    "SSI -> GET DATA MASTER CABANG HR SSI": "0 0 19 * * *",
    "SSI -> GET DATA MASTER CABANG HR MKN": "0 1 19 * * *",
    "SSI -> GET DATA MASTER CABANG HR BPI": "0 2 19 * * *",
    "SSI -> GET DATA MASTER PEGAWAI HR SSI": "0 4 19 * * *",
    "SSI -> GET DATA MASTER PEGAWAI HR MKN": "0 5 19 * * *",
    "SSI -> GET DATA MASTER PEGAWAI HR BPI": "0 6 19 * * *",
    
    # MKN
    "MKN -> GET DATA MASTER CABANG HR MKN": "0 11 19 * * *",
    "MKN -> GET DATA MASTER PEGAWAI HR SSI": "0 14 19 * * *",
    "MKN -> GET DATA MASTER PEGAWAI HR MKN": "0 15 19 * * *",
    "MKN -> GET DATA MASTER PEGAWAI HR BPI": "0 16 19 * * *",
    
    # BPI
    "BPI -> GET DATA MASTER CABANG HR": "0 22 19 * * *",
    "BPI -> GET DATA MASTER PEGAWAI HR SSI": "0 24 19 * * *",
    "BPI -> GET DATA MASTER PEGAWAI MKN": "0 25 19 * * *",
    "BPI -> GET DATA MASTER PEGAWAI HR BPI": "0 26 19 * * *",
    
    # CCL (19:30)
    "CCL -> GET DATA MASTER CABANG HR": "0 30 19 * * *",
    "CCL -> GET DATA MASTER PEGAWAI HR": "0 31 19 * * *",
    
    # CJA (19:35)
    "CJA -> GET DATA MASTER CABANG HR": "0 35 19 * * *",
    "CJA -> GET DATA MASTER PEGAWAI HR": "0 36 19 * * *",
    
    # CMU (19:40)
    "CMU -> GET DATA MASTER CABANG HR": "0 40 19 * * *",
    "CMU -> GET DATA MASTER PEGAWAI HR": "0 41 19 * * *",
    
    # LPM (19:45)
    "LPM -> GET DATA MASTER CABANG HR LPM": "0 45 19 * * *",
    "LPM -> GET DATA MASTER CABANG HR TWM": "0 46 19 * * *",
    "LPM -> GET DATA MASTER PEGAWAI HR LPM": "0 47 19 * * *",
    "LPM -> GET DATA MASTER PEGAWAI HR TWM": "0 48 19 * * *",
    
    # LPM BENGKEL (19:50)
    "LPM BENGKEL -> GET DATA MASTER CABANG HR": "0 50 19 * * *",
    "LPM BENGKEL -> GET DATA MASTER PEGAWAI HR": "0 51 19 * * *",
    
    # MAM (19:55)
    "MAM -> GET DATA MASTER CABANG HR": "0 55 19 * * *",
    "MAM -> GET DATA MASTER PEGAWAI HR": "0 56 19 * * *",
    
    # MBI (20:00)
    "MBI -> GET DATA MASTER CABANG HR": "0 0 20 * * *",
    "MBI -> GET DATA MASTER PEGAWAI  HR": "0 1 20 * * *",
    
    # MPI (20:05)
    "MPI -> GET DATA MASTER CABANG HR": "0 5 20 * * *",
    "MPI -> GET DATA MASTER PEGAWAI HR": "0 6 20 * * *",
    
    # MPS (20:10)
    "MPS -> GET DATA MASTER CABANG HR": "0 10 20 * * *",
    "MPS -> GET DATA MASTER PEGAWAI HR": "0 11 20 * * *",
    
    # TWM (20:15)
    "TWM -> GET DATA MASTER CABANG HR TWM": "0 15 20 * * *",
    "TWM -> GET DATA MASTER PEGAWAI TWM": "0 16 20 * * *",
    "TWM -> GET DATA MASTER PEGAWAI LPM": "0 17 20 * * *",
}

print(f"Total mapped items: {len(schedule_map)}")

# Verify against remote items
cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "curl -s http://localhost:8081/api/api-schedulers"
]

res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
data = json.loads(res.stdout)
target = [x for x in data if x.get("groupName") in ["GET-DATA-MASTER-CABANG-HR", "GET-DATA-MASTER-PEGAWAI-HR"]]

print(f"Total target items on server: {len(target)}")
missing = []
for t in target:
    if t["name"] not in schedule_map:
        missing.append(t["name"])

if missing:
    print("MISSING ITEMS IN MAP:", missing)
else:
    print("ALL 37 ITEMS PERFECTLY MATCHED!")
