from datetime import datetime, timedelta

pts = [
    "BPI", "CCL", "CJA", "CMU", "LPM", "LPM BENGKEL", 
    "MAM", "MBI", "MKN", "MPI", "MPS", "SSI", "TWM"
]

base_time = datetime.strptime("19:30", "%H:%M")

print(f"{'PT':<15} | {'Cabang HR':<12} | {'Cabang Cron':<16} | {'Pegawai HR':<12} | {'Pegawai Cron':<16}")
print("-" * 80)

for i, pt in enumerate(pts):
    c_time = base_time + timedelta(minutes=5 * i)
    p_time = c_time + timedelta(minutes=3)
    
    c_cron = f"0 {c_time.minute} {c_time.hour} * * *"
    p_cron = f"0 {p_time.minute} {p_time.hour} * * *"
    
    print(f"{pt:<15} | {c_time.strftime('%H:%M'):<12} | {c_cron:<16} | {p_time.strftime('%H:%M'):<12} | {p_cron:<16}")
