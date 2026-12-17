import subprocess
import json

def get_queries():
    cmd = """
    export PGPASSWORD='dataAnalyticW2024'
    psql -h war.darkosuite.com -p 8832 -U postgres -d data_setting_sync -t -A -F '|||' -c "SELECT target_table, query FROM sch_sync.data_warehouse_pipelines"
    """
    out = subprocess.check_output(cmd, shell=True).decode('utf-8')
    queries = {}
    for line in out.split('\n'):
        if '|||' in line:
            parts = line.split('|||', 1)
            queries[parts[0]] = parts[1]
    return queries

q = get_queries()
print("trd_penjualan:")
print(q.get('trd_penjualan', 'NOT FOUND'))
print("trd_spb:")
print(q.get('trd_spb', 'NOT FOUND'))
