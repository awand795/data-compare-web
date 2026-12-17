import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== 1. MKN PostgreSQL count for sch_erp_hr.mhs_pegawai_hr ===")
cmd_pg = "PGPASSWORD='MknJakarta' psql -h 127.0.0.1 -p 38689 -U dbadmin -d mkndarkoerp -t -A -c 'SELECT count(*) FROM sch_erp_hr.mhs_pegawai_hr;'"
out_pg, err_pg = run_ssh(cmd_pg)
print("PG count:", out_pg.strip())
if err_pg: print("PG err:", err_pg)

print("\n=== 2. ClickHouse count for v_ms_pegawai_hr WHERE kode_perusahaan = 'P003' ===")
cmd_ch = """clickhouse-client --password 'click!EnergyData@202608' --query "SELECT count() FROM dw_erp.v_ms_pegawai_hr WHERE kode_perusahaan = 'P003';" """
out_ch, _ = run_ssh(cmd_ch)
print("CH count:", out_ch.strip())

print("\n=== 3. Check Kafka topics for MKN pegawai ===")
cmd_top = "/opt/kafka_2.13-3.7.1/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list | grep -E 'p003.*pegawai'"
out_top, _ = run_ssh(cmd_top)
print("Kafka topics found for p003 pegawai:\n", out_top.strip())

print("\n=== 4. Check all Kafka Connect sink connectors for ms_pegawai_hr ===")
cmd_sinks = """python3 -c "
import urllib.request, json
conns = json.load(urllib.request.urlopen('http://127.0.0.1:8083/connectors'))
for c in conns:
    if 'pegawai_hr' in c:
        cfg = json.load(urllib.request.urlopen(f'http://127.0.0.1:8083/connectors/{c}/config'))
        print(f'Connector: {c}')
        print('  topics:', cfg.get('topics'))
" """
out_sinks, _ = run_ssh(cmd_sinks)
print(out_sinks.strip())

print("\n=== 5. Check ClickHouse MVs for dw_erp.ms_pegawai_hr ===")
cmd_mvs = """clickhouse-client --password 'click!EnergyData@202608' --query "
SELECT name 
FROM system.tables 
WHERE database = 'dw_erp' AND engine = 'MaterializedView' AND create_table_query LIKE '%ms_pegawai_hr%'
ORDER BY name;
" """
out_mvs, _ = run_ssh(cmd_mvs)
print("MVs targeting ms_pegawai_hr:\n", out_mvs.strip())
