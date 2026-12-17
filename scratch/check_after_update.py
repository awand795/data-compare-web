import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = "/opt/kafka_2.13-3.7.1/bin/kafka-run-class.sh org.apache.kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_system_mhs_langganan --time -1"
out, _ = run_ssh(cmd)
print("Latest offset now:", out.strip())

cmd2 = """clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_ms_langganan WHERE kode_perusahaan = 'P001';" """
out2, _ = run_ssh(cmd2)
print("ClickHouse count now:", out2.strip())
