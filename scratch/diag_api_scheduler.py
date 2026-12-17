"""READ-ONLY diagnostic for API scheduler ClickHouse Code 117 error."""
import urllib.request
import urllib.parse
import json
import base64

PG_HOST = "war.darkosuite.com"
PG_PORT = 8832
PG_DB = "data_setting_sync"
PG_USER = "postgres"
PG_PASS = "dataAnalyticW2024"

CH_URL = "http://war.darkosuite.com:8123/"
CH_USER = "darkosync"
CH_PASS = "darkoSync9292"


def ch_q(sql, url=CH_URL):
    req = urllib.request.Request(url + "?query=" + urllib.parse.quote(sql))
    req.add_header("X-ClickHouse-User", CH_USER)
    req.add_header("X-ClickHouse-Key", CH_PASS)
    try:
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace").strip()
    except Exception as e:
        return f"ERROR: {e}"


print("=" * 70)
print("1) API SCHEDULER CONFIGS (Postgres)")
print("=" * 70)
try:
    import psycopg2
    conn = psycopg2.connect(host=PG_HOST, port=PG_PORT, database=PG_DB, user=PG_USER, password=PG_PASS, connect_timeout=15)
    cur = conn.cursor()

    # discover schema + tables
    cur.execute("SELECT table_schema, table_name FROM information_schema.tables WHERE table_name LIKE '%sched%' OR table_name LIKE '%api%' OR table_name LIKE '%connection%' ORDER BY 1,2")
    print("tables:", cur.fetchall())

    cur.execute("SELECT table_schema FROM information_schema.tables WHERE table_name='api_scheduler_configs'")
    sch = cur.fetchone()
    sch = sch[0] if sch else 'public'
    print("schema for api_scheduler_configs:", sch)

    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='api_scheduler_configs' ORDER BY ordinal_position")
    cols = [r[0] for r in cur.fetchall()]
    print("api_scheduler_configs columns:", cols)

    cur.execute(f"SELECT * FROM \"{sch}\".api_scheduler_configs")
    rows = cur.fetchall()
    for r in rows:
        d = dict(zip(cols, r))
        print("-" * 60)
        print("id:", d.get("id"))
        print("name:", d.get("name"))
        print("url:", d.get("url"))
        print("target_table:", d.get("target_table"))
        print("target_connection_id:", d.get("target_connection_id"))
        print("kode_data:", d.get("kode_data"))
        print("active:", d.get("active"))
        print("last_status:", d.get("last_run_status"), "| last_error:", str(d.get("last_run_error"))[:300] if d.get("last_run_error") else None)

        tconn = d.get("target_connection_id")
        if tconn:
            cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name='connections' ORDER BY ordinal_position")
            ccols = [r[0] for r in cur.fetchall()]
            print("connections columns:", ccols)
            cur.execute(f"SELECT * FROM \"{sch}\".connections WHERE id=%s", (tconn,))
            crow = cur.fetchone()
            if crow:
                cd = dict(zip(ccols, crow))
                print("target connection:", cd)
            else:
                # password may be encrypted; try by name
                cur.execute(f"SELECT * FROM \"{sch}\".connections")
                for r2 in cur.fetchall():
                    print("conn row:", dict(zip(ccols, r2)))
    cur.close()
    conn.close()
except Exception as e:
    print("PG ERROR:", e)

print()
print("=" * 70)
print("2) CLICKHOUSE: TABLES + RECENT EXCEPTIONS")
print("=" * 70)
print("-- SHOW TABLES (sample) --")
print(ch_q("SHOW TABLES"))
print()
print("-- DESCRIBE test_target --")
print(ch_q("DESCRIBE TABLE test_target"))
print()
print("-- last 8 ClickHouse exceptions (full text) --")
print(ch_q("SELECT event_time, left(exception, 2000) AS exc FROM system.query_log WHERE exception != '' AND type != 'QueryStart' ORDER BY event_time DESC LIMIT 8 FORMAT TSVWithNames"))
print()
print("-- last 8 ClickHouse exceptions (full text) --")
print(ch_q("SELECT event_time, left(exception, 1000) AS exc, left(query, 300) AS q FROM system.query_log WHERE exception != '' AND type != 'QueryStart' ORDER BY event_time DESC LIMIT 8 FORMAT TSVWithNames"))
