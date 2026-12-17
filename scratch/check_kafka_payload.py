import subprocess
import json

cmd = "/opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan --from-beginning --timeout-ms 5000 | grep 'SO00526005396' | head -n 3"
try:
    out = subprocess.check_output(cmd, shell=True).decode('utf-8')
    for line in out.strip().split('\n'):
        if line:
            obj = json.loads(line)
            payload = obj.get('payload', obj)
            print("Keys:", list(payload.keys())[:15])
            print("Sample:", {k: payload.get(k) for k in ['no_ord_jl', 'no_proses_jl', 'no_fak_jl', '__deleted', '__op', '__ts_ms'] if k in payload})
except Exception as e:
    print("Error:", e)
