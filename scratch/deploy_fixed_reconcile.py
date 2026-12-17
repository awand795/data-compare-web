import subprocess

reconcile_script = r'''#!/usr/bin/env python3
import psycopg2
import urllib.request
import urllib.parse
import base64
import time
import sys
import os
from datetime import datetime

print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] === STARTING RECONCILIATION FOR MBI & MPI ===")

CH_PASS = "click!EnergyData@202608"
PG_PORT = 35190
PG_USER = "dbadmin"
PG_PASS = "PosMedan"
PG_HOST = "127.0.0.1"

def query_ch(sql):
    p = subprocess.run(["clickhouse-client", "--password", CH_PASS, "--database", "dw_erp", "--multiquery"], input=sql, capture_output=True, text=True)
    if p.returncode != 0:
        raise Exception(f"CH Error: {p.stderr.strip()}")
    return p.stdout.strip()

def wait_mutations(tbl):
    for _ in range(60):
        mut = query_ch(f"SELECT count() FROM system.mutations WHERE database='dw_erp' AND table='{tbl}' AND is_done=0;").strip()
        if mut == "0":
            break
        time.sleep(1)

TABLE_DEFS = [
    {
        "table": "trd_pemindahan_barang",
        "schema": "sch_erp_gudang",
        "date_col": "input_dt",
        "pks": ["no_tran", "kode_barang"],
        "where": "EXTRACT(YEAR FROM input_dt) >= 2023"
    },
    {
        "table": "trh_pemindahan_barang",
        "schema": "sch_erp_gudang",
        "date_col": "tgl_tran",
        "pks": ["no_tran"],
        "where": "EXTRACT(YEAR FROM tgl_tran) >= 2023"
    },
    {
        "table": "trd_penjualan",
        "schema": "sch_erp_inventory",
        "date_col": "tgl_ord_jl",
        "pks": ["no_ord_jl", "no_proses_jl", "kode_barang", "kode_status_jual"],
        "where": "EXTRACT(YEAR FROM tgl_ord_jl) >= 2023"
    },
    {
        "table": "trh_penjualan",
        "schema": "sch_erp_inventory",
        "date_col": "tgl_fak_jl",
        "pks": ["no_ord_jl", "no_proses_jl"],
        "where": "EXTRACT(YEAR FROM tgl_fak_jl) >= 2023"
    },
    {
        "table": "trm_harga_pokok_tran",
        "schema": "sch_erp_inventory",
        "date_col": "tgl_acc",
        "pks": ["kode_tran", "no_tran", "no_ref", "kode_cabang", "kode_barang"],
        "where": "EXTRACT(YEAR FROM tgl_acc) >= 2023"
    }
]

BRANCHES = [
    {"name": "MBI", "code": "P201", "db": "mbidarkopos"},
    {"name": "MPI", "code": "P203", "db": "tpidarkopos"}
]

def clean_excess_rows(tbl, b_code, pks, extra_set):
    if not extra_set:
        return
    print(f"       -> Cleaning {len(extra_set)} excess rows from CH dw_erp.{tbl}...")
    extra_list = list(extra_set)
    for i in range(0, len(extra_list), 50):
        chunk = extra_list[i:i+50]
        if len(pks) == 1:
            escaped_items = []
            for k in chunk:
                esc = k.replace("'", "\\'")
                escaped_items.append(f"'{esc}'")
            items_str = ", ".join(escaped_items)
            sql_del = f"ALTER TABLE dw_erp.{tbl} DELETE WHERE kode_perusahaan='{b_code}' AND {pks[0]} IN ({items_str});"
        else:
            tuples = []
            for k in chunk:
                parts = [p.replace("'", "\\'") for p in k.split('||')]
                tuples.append("(" + ", ".join([f"'{p}'" for p in parts]) + ")")
            items_str = ", ".join(tuples)
            pks_str = ", ".join(pks)
            sql_del = f"ALTER TABLE dw_erp.{tbl} DELETE WHERE kode_perusahaan='{b_code}' AND ({pks_str}) IN ({items_str});"
        query_ch(sql_del)
    wait_mutations(tbl)

def backfill_missing_rows(cur_pg, tbl, schema, b_code, pks, missing_set):
    if not missing_set:
        return
    print(f"       -> Backfilling {len(missing_set)} missing rows into CH dw_erp.{tbl}...")
    
    # 1. First ensure old deleted / tombstone records are cleaned so fresh rows are accepted
    clean_excess_rows(tbl, b_code, pks, missing_set)

    # 2. Get ClickHouse columns
    cols_raw = query_ch(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TabSeparated;").strip()
    cols_ch = set(c.strip() for c in cols_raw.splitlines() if c.strip())
    
    # 3. Get Postgres columns
    cur_pg.execute(f"SELECT column_name FROM information_schema.columns WHERE table_schema = '{schema}' AND table_name = '{tbl}';")
    cols_pg = [r[0] for r in cur_pg.fetchall()]
    
    # Intersect so only valid columns common to BOTH are selected
    cols = [c for c in cols_pg if c in cols_ch]

    missing_list = list(missing_set)
    for i in range(0, len(missing_list), 100):
        chunk = missing_list[i:i+100]
        where_conds = []
        for k in chunk:
            parts = [p.replace("'", "''") for p in k.split('||')]
            c_pairs = []
            for j in range(len(pks)):
                if parts[j] == '':
                    c_pairs.append(f"({pks[j]} = '' OR {pks[j]} IS NULL)")
                else:
                    c_pairs.append(f"{pks[j]} = '{parts[j]}'")
            where_conds.append("(" + " AND ".join(c_pairs) + ")")

        fetch_sql = f"SELECT {', '.join(cols)} FROM {schema}.{tbl} WHERE {' OR '.join(where_conds)};"
        cur_pg.execute(fetch_sql)
        fetched_rows = cur_pg.fetchall()

        insert_data = []
        for r in fetched_rows:
            row_vals = [f"'{b_code}'"]
            for val in r:
                if val is None:
                    row_vals.append("NULL")
                elif isinstance(val, (int, float)):
                    row_vals.append(str(val))
                elif isinstance(val, (str,)):
                    escaped = val.replace('\\', '\\\\').replace("'", "\\'")
                    row_vals.append(f"'{escaped}'")
                else:
                    row_vals.append(f"'{str(val)}'")
            row_vals.append(str(int(time.time() * 1000)))
            row_vals.append("0")
            insert_data.append("(" + ", ".join(row_vals) + ")")

        if insert_data:
            ch_cols = "kode_perusahaan, " + ", ".join(cols) + ", version, is_deleted"
            insert_sql = f"INSERT INTO dw_erp.{tbl} ({ch_cols}) VALUES " + ", ".join(insert_data) + ";"
            query_ch(insert_sql)

for b in BRANCHES:
    b_name = b["name"]
    b_code = b["code"]
    b_db = b["db"]
    print(f"\n--- Processing Branch: {b_name} ({b_code} - {b_db}) ---")

    try:
        conn_pg = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname=b_db, user=PG_USER, password=PG_PASS, connect_timeout=10)
        conn_pg.autocommit = True
        cur_pg = conn_pg.cursor()
    except Exception as e:
        print(f"ERROR connecting to PG {b_db}: {e}")
        continue

    for tdef in TABLE_DEFS:
        tbl = tdef["table"]
        schema = tdef["schema"]
        pks = tdef["pks"]
        date_col = tdef["date_col"]
        where_clause = tdef["where"]

        try:
            cur_pg.execute(f"SELECT count(1) FROM {schema}.{tbl} WHERE {where_clause};")
            pg_total = cur_pg.fetchone()[0]

            ch_total_str = query_ch(f"SELECT count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='{b_code}';").strip()
            ch_total = int(ch_total_str) if ch_total_str else 0

            diff = ch_total - pg_total
            if diff == 0:
                print(f"  [{b_name}] {tbl:<25}: OK (MATCH = {pg_total})")
                continue

            print(f"  [{b_name}] {tbl:<25}: DIFF! PG={pg_total}, CH={ch_total} (Diff={diff:+d})")

            # Check monthly distribution
            cur_pg.execute(f"SELECT EXTRACT(YEAR FROM {date_col})::int, EXTRACT(MONTH FROM {date_col})::int, count(1) FROM {schema}.{tbl} WHERE {where_clause} GROUP BY 1, 2;")
            pg_months = {(r[0], r[1]): r[2] for r in cur_pg.fetchall()}

            ch_months_raw = query_ch(f"SELECT toYear({date_col}), toMonth({date_col}), count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='{b_code}' GROUP BY 1, 2 FORMAT TabSeparated;").strip()
            ch_months = {}
            for line in ch_months_raw.splitlines():
                if line.strip():
                    p = line.split('\t')
                    ch_months[(int(p[0]), int(p[1]))] = int(p[2])

            diff_months = []
            all_m_keys = set(pg_months.keys()) | set(ch_months.keys())
            for ym in sorted(all_m_keys):
                p_c = pg_months.get(ym, 0)
                c_c = ch_months.get(ym, 0)
                if p_c != c_c:
                    diff_months.append((ym[0], ym[1], p_c, c_c))

            total_extra = 0
            total_missing = 0

            if diff_months:
                print(f"    -> Diagnosing {len(diff_months)} differing month(s)...")
                for yr, mo, p_c, c_c in diff_months:
                    print(f"       Month {yr}-{mo:02d}: PG={p_c}, CH={c_c} (Diff={c_c - p_c:+d})")

                    pk_cols_pg = ", ".join([f"COALESCE({col}::text, '')" for col in pks])
                    cur_pg.execute(f"SELECT concat_ws('||', {pk_cols_pg}) FROM {schema}.{tbl} WHERE EXTRACT(YEAR FROM {date_col}) = {yr} AND EXTRACT(MONTH FROM {date_col}) = {mo};")
                    pg_keys = set(r[0] for r in cur_pg.fetchall())

                    pk_cols_ch = ", ".join([f"toString({col})" for col in pks])
                    sql_ch = f"SELECT concat_ws('||', {pk_cols_ch}) FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{b_code}' AND toYear({date_col}) = {yr} AND toMonth({date_col}) = {mo} FORMAT TabSeparated;"
                    ch_raw = query_ch(sql_ch).strip()
                    ch_keys = set(k for k in ch_raw.splitlines() if k)

                    extra = ch_keys - pg_keys
                    missing = pg_keys - ch_keys
                    total_extra += len(extra)
                    total_missing += len(missing)

                    clean_excess_rows(tbl, b_code, pks, extra)
                    backfill_missing_rows(cur_pg, tbl, schema, b_code, pks, missing)
            else:
                # Fallback: difference exists but month grouping didn't catch (e.g. NULL dates)
                print(f"    -> Falling back to full key check for {tbl}...")
                pk_cols_pg = ", ".join([f"COALESCE({col}::text, '')" for col in pks])
                cur_pg.execute(f"SELECT concat_ws('||', {pk_cols_pg}) FROM {schema}.{tbl} WHERE {where_clause};")
                pg_keys = set(r[0] for r in cur_pg.fetchall())

                pk_cols_ch = ", ".join([f"toString({col})" for col in pks])
                sql_ch = f"SELECT concat_ws('||', {pk_cols_ch}) FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{b_code}' FORMAT TabSeparated;"
                ch_raw = query_ch(sql_ch).strip()
                ch_keys = set(k for k in ch_raw.splitlines() if k)

                extra = ch_keys - pg_keys
                missing = pg_keys - ch_keys
                clean_excess_rows(tbl, b_code, pks, extra)
                backfill_missing_rows(cur_pg, tbl, schema, b_code, pks, missing)

            if diff_months or diff != 0:
                query_ch(f"OPTIMIZE TABLE dw_erp.{tbl} FINAL;")
                final_ch = int(query_ch(f"SELECT count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='{b_code}';").strip())
                print(f"    -> [{b_name}] {tbl} Reconciled! New CH Count: {final_ch} (PG: {pg_total})")

        except Exception as ex:
            print(f"ERROR processing [{b_name}] {tbl}: {ex}")

    conn_pg.close()

print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] === RECONCILIATION COMPLETED SUCCESSFULLY ===")
'''

# Upload to /home/awanda/nightly_reconcile_mbi_mpi.py
cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "cat > /home/awanda/nightly_reconcile_mbi_mpi.py"
]

res = subprocess.run(cmd, input=reconcile_script, capture_output=True, text=True, encoding='utf-8', errors='replace')
print("Deploy status:", res.returncode)
if res.stderr:
    print("Deploy stderr:", res.stderr)
