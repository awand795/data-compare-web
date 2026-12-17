import urllib.request
import json

sources = ['source-p001_ssi_erp-shared', 'source-p003_mkn_erp-shared', 'source-p011_bpi_erp-shared']
tables_to_check = ['trm_penjualan_merek', 'trm_penjualan_faktur']

for s in sources:
    try:
        req = urllib.request.Request(f'http://localhost:8083/connectors/{s}/config')
        with urllib.request.urlopen(req) as response:
            cfg = json.loads(response.read().decode('utf-8'))
            
            table_list = cfg.get('table.include.list', '')
            print(f"\n--- {s} ---")
            for t in tables_to_check:
                if t in table_list:
                    print(f"{t}: FOUND in table.include.list")
                else:
                    print(f"{t}: MISSING in table.include.list")
    except Exception as e:
        print(f"Failed to check {s}: {e}")
