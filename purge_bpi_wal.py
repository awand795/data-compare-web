import urllib.request
import json
import time
import psycopg2

debezium_api = "http://localhost:8083/connectors"
c_name = "source-p011_bpi_erp-shared"

print("1. Pausing BPI connector...")
try:
    r = urllib.request.Request(f"{debezium_api}/{c_name}/pause", method="PUT")
    print("Pause status:", urllib.request.urlopen(r).status)
except Exception as e:
    print("Pause error:", e)

time.sleep(2)

print("\n2. Resetting slot and running CHECKPOINT on BPI database...")
try:
    import socket
    # Try connecting to tasks.backend or host 127.0.0.1 via docker network
    conn_host = "tasks.backend"
    try:
        socket.gethostbyname("tasks.backend")
    except:
        conn_host = "127.0.0.1"
        
    conn = psycopg2.connect(
        host=conn_host,
        port=38237,
        dbname="bpidarkoerp",
        user="dbadmin",
        password="SsiJakarta",
        connect_timeout=10
    )
    conn.autocommit = True
    cur = conn.cursor()
    
    cur.execute("SELECT pid FROM pg_stat_activity WHERE query LIKE '%walsender%' OR query LIKE '%slot_p011_bpi%';")
    pids = [r[0] for r in cur.fetchall()]
    print(f"Terminating {len(pids)} blocking PIDs:", pids)
    for p in pids:
        try:
            cur.execute(f"SELECT pg_terminate_backend({p})")
        except Exception as ex:
            print(f"Error terminating PID {p}:", ex)
            
    time.sleep(2)
    
    try:
        cur.execute("SELECT pg_drop_replication_slot('slot_p011_bpi_erp_shared')")
        print("Dropped slot_p011_bpi_erp_shared successfully!")
    except Exception as e:
        print("Drop slot note:", e)
        
    try:
        cur.execute("SELECT pg_create_logical_replication_slot('slot_p011_bpi_erp_shared', 'pgoutput')")
        print("Recreated slot_p011_bpi_erp_shared successfully!")
    except Exception as e:
        print("Create slot note:", e)
        
    cur.execute("CHECKPOINT;")
    print("CHECKPOINT executed successfully!")
    cur.close()
    conn.close()
except Exception as e:
    print("Database error:", e)

time.sleep(2)

print("\n3. Resuming BPI connector...")
try:
    r = urllib.request.Request(f"{debezium_api}/{c_name}/resume", method="PUT")
    print("Resume status:", urllib.request.urlopen(r).status)
except Exception as e:
    print("Resume error:", e)
