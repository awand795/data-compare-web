import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== Check if ClickHouse has raw CDC table for MKN pegawai_hr ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT name, engine, total_rows 
FROM system.tables 
WHERE database = 'dw_erp' AND name LIKE '%p003%pegawai%';
" """
out, _ = run_ssh(cmd)
print(out)

print("=== Check Kafka messages in cdc_p003_mkn_erp_sch_erp_hr_mhs_pegawai_hr ===")
cmd2 = "/opt/kafka_2.13-3.7.1/bin/kafka-run-class.sh org.apache.kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic cdc_p003_mkn_erp_sch_erp_hr_mhs_pegawai_hr --time -1"
out2, _ = run_ssh(cmd2)
print("Kafka offset for p003 pegawai_hr:", out2.strip())

print("\n=== Check if the 2 missing NIPs exist in SSI PostgreSQL database ===")
cmd3 = """PGPASSWORD='SsiJakarta' psql -h 127.0.0.1 -p 41648 -U dbadmin -d ssidarkoerp -c "
SELECT nip, nama_pegawai, kode_perusahaan FROM sch_erp_hr.mhs_pegawai_hr WHERE nip IN ('035/MKN-PLM/MKT/I/26', '001/MKN-PKU/MKT/VII/22');
" """
out3, _ = run_ssh(cmd3)
print("SSI Postgres search for the 2 missing NIPs:\n", out3)
