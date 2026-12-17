  1: #!/usr/bin/env python3
  2: import psycopg2
  3: import urllib.request
  4: import urllib.parse
  5: import base64
  6: import time
  7: import sys
  8: import os
  9: from datetime import datetime
 10: 
 11: print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] === STARTING RECONCILIATION FOR MBI & MPI ===")
 12: 
 13: CH_PASS = "click!EnergyData@202608"
 14: PG_PORT = 35190
 15: PG_USER = "dbadmin"
 16: PG_PASS = "PosMedan"
 17: PG_HOST = "127.0.0.1"
 18: 
 19: def query_ch(sql):
 20:     p = subprocess.run(["clickhouse-client", "--password", CH_PASS, "--database", "dw_erp", "--multiquery"], input=sql, capture_output=True, text=True)
 21:     if p.returncode != 0:
 22:         raise Exception(f"CH Error: {p.stderr.strip()}")
 23:     return p.stdout.strip()
 24: 
 25: def wait_mutations(tbl):
 26:     for _ in range(60):
 27:         mut = query_ch(f"SELECT count() FROM system.mutations WHERE database='dw_erp' AND table='{tbl}' AND is_done=0;").strip()
 28:         if mut == "0":
 29:             break
 30:         time.sleep(1)
 31: 
 32: TABLE_DEFS = [
 33:     {
 34:         "table": "trd_pemindahan_barang",
 35:         "schema": "sch_erp_gudang",
 36:         "date_col": "input_dt",
 37:         "pks": ["no_tran", "kode_barang"],
 38:         "where": "EXTRACT(YEAR FROM input_dt) >= 2023"
 39:     },
 40:     {
 41:         "table": "trh_pemindahan_barang",
 42:         "schema": "sch_erp_gudang",
 43:         "date_col": "tgl_tran",
 44:         "pks": ["no_tran"],
 45:         "where": "EXTRACT(YEAR FROM tgl_tran) >= 2023"
 46:     },
 47:     {
 48:         "table": "trd_penjualan",
 49:         "schema": "sch_erp_inventory",
 50:         "date_col": "tgl_ord_jl",
 51:         "pks": ["no_ord_jl", "no_proses_jl", "kode_barang", "kode_status_jual"],
 52:         "where": "EXTRACT(YEAR FROM tgl_ord_jl) >= 2023"
 53:     },
 54:     {
 55:         "table": "trh_penjualan",
 56:         "schema": "sch_erp_inventory",
 57:         "date_col": "tgl_fak_jl",
 58:         "pks": ["no_ord_jl", "no_proses_jl"],
 59:         "where": "EXTRACT(YEAR FROM tgl_fak_jl) >= 2023"
 60:     },
 61:     {
 62:         "table": "trm_harga_pokok_tran",
 63:         "schema": "sch_erp_inventory",
 64:         "date_col": "tgl_acc",
 65:         "pks": ["kode_tran", "no_tran", "no_ref", "kode_cabang", "kode_barang"],
 66:         "where": "EXTRACT(YEAR FROM tgl_acc) >= 2023"
 67:     }
 68: ]
 69: 
 70: BRANCHES = [
 71:     {"name": "MBI", "code": "P201", "db": "mbidarkopos"},
 72:     {"name": "MPI", "code": "P203", "db": "tpidarkopos"}
 73: ]
 74: 
 75: def clean_excess_rows(tbl, b_code, pks, extra_set):
 76:     if not extra_set:
 77:         return
 78:     print(f"       -> Cleaning {len(extra_set)} excess rows from CH dw_erp.{tbl}...")
 79:     extra_list = list(extra_set)
 80:     for i in range(0, len(extra_list), 50):
 81:         chunk = extra_list[i:i+50]
 82:         if len(pks) == 1:
 83:             escaped_items = []
 84:             for k in chunk:
 85:                 esc = k.replace("'", "\\'")
 86:                 escaped_items.append(f"'{esc}'")
 87:             items_str = ", ".join(escaped_items)
 88:             sql_del = f"ALTER TABLE dw_erp.{tbl} DELETE WHERE kode_perusahaan='{b_code}' AND {pks[0]} IN ({items_str});"
 89:         else:
 90:             tuples = []
 91:             for k in chunk:
 92:                 parts = [p.replace("'", "\\'") for p in k.split('||')]
 93:                 tuples.append("(" + ", ".join([f"'{p}'" for p in parts]) + ")")
 94:             items_str = ", ".join(tuples)
 95:             pks_str = ", ".join(pks)
 96:             sql_del = f"ALTER TABLE dw_erp.{tbl} DELETE WHERE kode_perusahaan='{b_code}' AND ({pks_str}) IN ({items_str});"
 97:         query_ch(sql_del)
 98:     wait_mutations(tbl)
 99: 
100: def backfill_missing_rows(cur_pg, tbl, schema, b_code, pks, missing_set):
101:     if not missing_set:
102:         return
103:     print(f"       -> Backfilling {len(missing_set)} missing rows into CH dw_erp.{tbl}...")
104:     
105:     # 1. First ensure old deleted / tombstone records are cleaned so fresh rows are accepted
106:     clean_excess_rows(tbl, b_code, pks, missing_set)
107: 
108:     # 2. Get ClickHouse columns
109:     cols_raw = query_ch(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{tbl}' AND name NOT IN ('sync_dt', 'is_deleted', 'version', 'kode_perusahaan') FORMAT TabSeparated;").strip()
110:     cols_ch = set(c.strip() for c in cols_raw.splitlines() if c.strip())
111:     
112:     # 3. Get Postgres columns
113:     cur_pg.execute(f"SELECT column_name FROM information_schema.columns WHERE table_schema = '{schema}' AND table_name = '{tbl}';")
114:     cols_pg = [r[0] for r in cur_pg.fetchall()]
115:     
116:     # Intersect so only valid columns common to BOTH are selected
117:     cols = [c for c in cols_pg if c in cols_ch]
118: 
119:     missing_list = list(missing_set)
120:     for i in range(0, len(missing_list), 100):
121:         chunk = missing_list[i:i+100]
122:         where_conds = []
123:         for k in chunk:
124:             parts = [p.replace("'", "''") for p in k.split('||')]
125:             c_pairs = []
126:             for j in range(len(pks)):
127:                 if parts[j] == '':
128:                     c_pairs.append(f"({pks[j]} = '' OR {pks[j]} IS NULL)")
129:                 else:
130:                     c_pairs.append(f"{pks[j]} = '{parts[j]}'")
131:             where_conds.append("(" + " AND ".join(c_pairs) + ")")
132: 
133:         fetch_sql = f"SELECT {', '.join(cols)} FROM {schema}.{tbl} WHERE {' OR '.join(where_conds)};"
134:         cur_pg.execute(fetch_sql)
135:         fetched_rows = cur_pg.fetchall()
136: 
137:         insert_data = []
138:         for r in fetched_rows:
139:             row_vals = [f"'{b_code}'"]
140:             for val in r:
141:                 if val is None:
142:                     row_vals.append("NULL")
143:                 elif isinstance(val, (int, float)):
144:                     row_vals.append(str(val))
145:                 elif isinstance(val, (str,)):
146:                     escaped = val.replace('\\', '\\\\').replace("'", "\\'")
147:                     row_vals.append(f"'{escaped}'")
148:                 else:
149:                     row_vals.append(f"'{str(val)}'")
150:             row_vals.append(str(int(time.time() * 1000)))
151:             row_vals.append("0")
152:             insert_data.append("(" + ", ".join(row_vals) + ")")
153: 
154:         if insert_data:
155:             ch_cols = "kode_perusahaan, " + ", ".join(cols) + ", version, is_deleted"
156:             insert_sql = f"INSERT INTO dw_erp.{tbl} ({ch_cols}) VALUES " + ", ".join(insert_data) + ";"
157:             query_ch(insert_sql)
158: 
159: for b in BRANCHES:
160:     b_name = b["name"]
161:     b_code = b["code"]
162:     b_db = b["db"]
163:     print(f"\n--- Processing Branch: {b_name} ({b_code} - {b_db}) ---")
164: 
165:     try:
166:         conn_pg = psycopg2.connect(host=PG_HOST, port=PG_PORT, dbname=b_db, user=PG_USER, password=PG_PASS, connect_timeout=10)
167:         conn_pg.autocommit = True
168:         cur_pg = conn_pg.cursor()
169:     except Exception as e:
170:         print(f"ERROR connecting to PG {b_db}: {e}")
171:         continue
172: 
173:     for tdef in TABLE_DEFS:
174:         tbl = tdef["table"]
175:         schema = tdef["schema"]
176:         pks = tdef["pks"]
177:         date_col = tdef["date_col"]
178:         where_clause = tdef["where"]
179: 
180:         try:
181:             cur_pg.execute(f"SELECT count(1) FROM {schema}.{tbl} WHERE {where_clause};")
182:             pg_total = cur_pg.fetchone()[0]
183: 
184:             ch_total_str = query_ch(f"SELECT count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='{b_code}';").strip()
185:             ch_total = int(ch_total_str) if ch_total_str else 0
186: 
187:             diff = ch_total - pg_total
188:             if diff == 0:
189:                 print(f"  [{b_name}] {tbl:<25}: OK (MATCH = {pg_total})")
190:                 continue
191: 
192:             print(f"  [{b_name}] {tbl:<25}: DIFF! PG={pg_total}, CH={ch_total} (Diff={diff:+d})")
193: 
194:             # Check monthly distribution
195:             cur_pg.execute(f"SELECT EXTRACT(YEAR FROM {date_col})::int, EXTRACT(MONTH FROM {date_col})::int, count(1) FROM {schema}.{tbl} WHERE {where_clause} GROUP BY 1, 2;")
196:             pg_months = {(r[0], r[1]): r[2] for r in cur_pg.fetchall()}
197: 
198:             ch_months_raw = query_ch(f"SELECT toYear({date_col}), toMonth({date_col}), count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='{b_code}' GROUP BY 1, 2 FORMAT TabSeparated;").strip()
199:             ch_months = {}
200:             for line in ch_months_raw.splitlines():
201:                 if line.strip():
202:                     p = line.split('\t')
203:                     ch_months[(int(p[0]), int(p[1]))] = int(p[2])
204: 
205:             diff_months = []
206:             all_m_keys = set(pg_months.keys()) | set(ch_months.keys())
207:             for ym in sorted(all_m_keys):
208:                 p_c = pg_months.get(ym, 0)
209:                 c_c = ch_months.get(ym, 0)
210:                 if p_c != c_c:
211:                     diff_months.append((ym[0], ym[1], p_c, c_c))
212: 
213:             total_extra = 0
214:             total_missing = 0
215: 
216:             if diff_months:
217:                 print(f"    -> Diagnosing {len(diff_months)} differing month(s)...")
218:                 for yr, mo, p_c, c_c in diff_months:
219:                     print(f"       Month {yr}-{mo:02d}: PG={p_c}, CH={c_c} (Diff={c_c - p_c:+d})")
220: 
221:                     pk_cols_pg = ", ".join([f"COALESCE({col}::text, '')" for col in pks])
222:                     cur_pg.execute(f"SELECT concat_ws('||', {pk_cols_pg}) FROM {schema}.{tbl} WHERE EXTRACT(YEAR FROM {date_col}) = {yr} AND EXTRACT(MONTH FROM {date_col}) = {mo};")
223:                     pg_keys = set(r[0] for r in cur_pg.fetchall())
224: 
225:                     pk_cols_ch = ", ".join([f"toString({col})" for col in pks])
226:                     sql_ch = f"SELECT concat_ws('||', {pk_cols_ch}) FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{b_code}' AND toYear({date_col}) = {yr} AND toMonth({date_col}) = {mo} FORMAT TabSeparated;"
227:                     ch_raw = query_ch(sql_ch).strip()
228:                     ch_keys = set(k for k in ch_raw.splitlines() if k)
229: 
230:                     extra = ch_keys - pg_keys
231:                     missing = pg_keys - ch_keys
232:                     total_extra += len(extra)
233:                     total_missing += len(missing)
234: 
235:                     clean_excess_rows(tbl, b_code, pks, extra)
236:                     backfill_missing_rows(cur_pg, tbl, schema, b_code, pks, missing)
237:             else:
238:                 # Fallback: difference exists but month grouping didn't catch (e.g. NULL dates)
239:                 print(f"    -> Falling back to full key check for {tbl}...")
240:                 pk_cols_pg = ", ".join([f"COALESCE({col}::text, '')" for col in pks])
241:                 cur_pg.execute(f"SELECT concat_ws('||', {pk_cols_pg}) FROM {schema}.{tbl} WHERE {where_clause};")
242:                 pg_keys = set(r[0] for r in cur_pg.fetchall())
243: 
244:                 pk_cols_ch = ", ".join([f"toString({col})" for col in pks])
245:                 sql_ch = f"SELECT concat_ws('||', {pk_cols_ch}) FROM dw_erp.{tbl} FINAL WHERE is_deleted=0 AND kode_perusahaan='{b_code}' FORMAT TabSeparated;"
246:                 ch_raw = query_ch(sql_ch).strip()
247:                 ch_keys = set(k for k in ch_raw.splitlines() if k)
248: 
249:                 extra = ch_keys - pg_keys
250:                 missing = pg_keys - ch_keys
251:                 clean_excess_rows(tbl, b_code, pks, extra)
252:                 backfill_missing_rows(cur_pg, tbl, schema, b_code, pks, missing)
253: 
254:             if diff_months or diff != 0:
255:                 query_ch(f"OPTIMIZE TABLE dw_erp.{tbl} FINAL;")
256:                 final_ch = int(query_ch(f"SELECT count() FROM dw_erp.v_{tbl} WHERE kode_perusahaan='{b_code}';").strip())
257:                 print(f"    -> [{b_name}] {tbl} Reconciled! New CH Count: {final_ch} (PG: {pg_total})")
258: 
259:         except Exception as ex:
260:             print(f"ERROR processing [{b_name}] {tbl}: {ex}")
261: 
262:     conn_pg.close()
263: 
264: print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] === RECONCILIATION COMPLETED SUCCESSFULLY ===")
