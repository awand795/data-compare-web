import subprocess
import json

cmd = "python3 -c \"from kafka import KafkaConsumer\" 2>/dev/null || pip install kafka-python 2>/dev/null || true"
# Let's use kafka-console-consumer on the server
cmd = "/opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_inventory_trh_penjualan --from-beginning --timeout-ms 5000 | grep 'SO00526005396' | head -n 5"
try:
    out = subprocess.check_output(cmd, shell=True).decode('utf-8')
    print("Messages from Kafka:")
    for line in out.strip().split('\n'):
        if line:
            data = json.loads(line)
            print("Payload:", {k: v for k, v in data.items() if k in ['no_ord_jl', 'no_proses_jl', 'no_fak_jl', '__deleted', '__ts_ms', '__op', 'version', 'is_deleted']})
except Exception as e:
    print("Error:", e)
