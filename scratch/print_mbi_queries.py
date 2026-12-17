import json

with open("scratch/mbi_mappings.json", "r", encoding="utf-8") as f:
    mappings = json.load(f)

for m in mappings:
    src_q = m.get("customQuerySource", "")
    tgt_q = m.get("customQueryTarget", "")
    
    # split by UNION ALL
    print("=== SOURCE QUERIES ===")
    for block in src_q.split("UNION ALL"):
        if any(x in block for x in ['PEMINDAHAN', 'TR-PENJUALAN-DETAIL', 'HARGA-POKOK-TRAN']):
            print(block.strip())
            print("-" * 40)
            
    print("\n=== TARGET QUERIES ===")
    for block in tgt_q.split("UNION ALL"):
        if any(x in block for x in ['PEMINDAHAN', 'TR-PENJUALAN-DETAIL', 'HARGA-POKOK-TRAN']):
            print(block.strip())
            print("-" * 40)
