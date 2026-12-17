import subprocess
import base64
import time

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

print("1. Updating 1 row JS0378 in SSI PostgreSQL...")
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
UPDATE sch_erp_system.mhs_langganan SET update_dt = now() WHERE kode_langganan = 'JS0378';
" """
out, err = run_ssh(cmd)
print("Update output:", out.strip())

time.sleep(3)

print("\n2. Checking Kafka topic offset...")
cmd_offset = "/opt/kafka_2.13-3.7.1/bin/kafka-run-class.sh org.apache.kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p001_ssi_erp_sch_erp_system_mhs_langganan --time -1"
out_off, _ = run_ssh(cmd_offset)
print("Topic offset:", out_off.strip())

print("\n3. Checking ClickHouse dw_erp.ms_langganan for JS0378...")
cmd_ch = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT kode_perusahaan, kode_langganan, nama_langganan, sync_dt 
FROM dw_erp.ms_langganan 
WHERE kode_langganan = 'JS0378';
" """
out_ch, _ = run_ssh(cmd_ch)
print("ClickHouse row:\n", out_ch.strip())
