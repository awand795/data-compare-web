import psycopg2
import urllib.request
import json

print("=== 1. CHECK REPLICATION SLOTS IN MBI & MPI ===")
# MBI (port 35190)
try:
    conn_mbi = psycopg2.connect(host='127.0.0.1', port=35190, user='dbadmin', password='PosMedan', dbname='mbidarkopos')
    cur_mbi = conn_mbi.cursor()
    cur_mbi.execute("SELECT slot_name, plugin, active, active_pid, restart_lsn, confirmed_flush_lsn FROM pg_replication_slots")
    print("MBI replication slots:")
    for r in cur_mbi.fetchall():
        print(" ", r)
    conn_mbi.close()
except Exception as e:
    print("MBI slot error:", e)

# MPI (port 38270)
try:
    conn_mpi = psycopg2.connect(host='127.0.0.1', port=38270, user='dbadmin', password='PosMedan', dbname='tpidarkopos')
    cur_mpi = conn_mpi.cursor()
    cur_mpi.execute("SELECT slot_name, plugin, active, active_pid, restart_lsn, confirmed_flush_lsn FROM pg_replication_slots")
    print("MPI replication slots:")
    for r in cur_mpi.fetchall():
        print(" ", r)
    conn_mpi.close()
except Exception as e:
    print("MPI slot error:", e)

print("\n=== 2. CHECK DEBEZIUM CONNECTOR STATUS & METRICS ===")
for c in ['source-p201_mbi_erp_pos-shared', 'source-p203_mpi_erp_pos-shared']:
    try:
        req = urllib.request.Request(f"http://127.0.0.1:8083/connectors/{c}/status")
        with urllib.request.urlopen(req) as resp:
            st = json.loads(resp.read().decode('utf-8'))
            print(f"{c}: connector={st['connector']['state']}, task0={st['tasks'][0]['state']}")
    except Exception as e:
        print(f"Error {c}: {e}")

print("\n=== 3. CHECK LAST ACTIVITY / LOGS IN KAFKA CONNECT ===")
try:
    import subprocess
    cmd = "journalctl -u kafka-connect --no-pager -n 50 --grep 'p201|p203' 2>/dev/null || true"
    out = subprocess.check_output(cmd, shell=True).decode('utf-8', errors='ignore')
    print("Journalctl tail:")
    for l in out.strip().split('\n')[-10:]:
        print(" ", l)
except Exception as e:
    print("Log check error:", e)
