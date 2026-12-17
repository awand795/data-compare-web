import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== 1. ClickHouse raw table cdc_p001_ssi_erp_sch_erp_system_mhs_langganan count ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT count(), uniqExact(kode_langganan) 
FROM dw_erp.cdc_p001_ssi_erp_sch_erp_system_mhs_langganan;
" """
out, _ = run_ssh(cmd)
print("Raw table count:", out.strip())

print("\n=== 2. Check if the 5 missing keys are in raw table ===")
cmd2 = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT kode_langganan 
FROM dw_erp.cdc_p001_ssi_erp_sch_erp_system_mhs_langganan 
WHERE kode_langganan IN ('SM0400', 'JS0378', 'JS0379', 'WS0949', 'SM0401');
" """
out2, _ = run_ssh(cmd2)
print("Keys found in raw table:", out2.strip())

print("\n=== 3. Check Kafka topic cdc_p001_ssi_erp_sch_erp_system_mhs_langganan latest offset ===")
cmd3 = "/opt/kafka_2.13-3.7.1/bin/kafka-run-class.sh org.apache.kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_system_mhs_langganan --time -1"
out3, _ = run_ssh(cmd3)
print("Latest offset:", out3.strip())

print("\n=== 4. Check earliest offset ===")
cmd4 = "/opt/kafka_2.13-3.7.1/bin/kafka-run-class.sh org.apache.kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_system_mhs_langganan --time -2"
out4, _ = run_ssh(cmd4)
print("Earliest offset:", out4.strip())

print("\n=== 5. Check consumer group offset for sink-clickhouse-ms_langganan-1786097994524 ===")
cmd5 = "/opt/kafka_2.13-3.7.1/bin/kafka-consumer-groups.sh --bootstrap-server 127.0.0.1:9092 --describe --group connect-sink-clickhouse-ms_langganan-1786097994524"
out5, _ = run_ssh(cmd5)
print("Consumer group describe:\n", out5)
