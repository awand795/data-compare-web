import urllib.request
import urllib.parse
import json

CH_URL = 'http://localhost:8123/'
CH_USER = 'darkosync'
CH_PASS = 'darkoSync9292'

def ch_query(query):
    req = urllib.request.Request(
        CH_URL + '?default_format=JSON',
        data=query.encode('utf-8'),
        method='POST'
    )
    req.add_header('X-ClickHouse-User', CH_USER)
    req.add_header('X-ClickHouse-Key', CH_PASS)
    
    try:
        with urllib.request.urlopen(req) as resp:
            data = resp.read().decode('utf-8')
            if data.strip():
                return json.loads(data)
            return None
    except Exception as e:
        print(f"Query failed: {query}")
        print(e)
        return None

def main():
    q = "SELECT table, name, type FROM system.columns WHERE database='default' AND type NOT LIKE 'Nullable%' AND is_in_primary_key=0 AND name NOT IN ('sync_dt', 'version', 'is_deleted')"
    res = ch_query(q)
    if not res or 'data' not in res:
        print("Failed to get columns")
        return
    
    alters_by_table = {}
    for row in res['data']:
        tbl = row['table']
        col = row['name']
        typ = row['type']
        
        if tbl not in alters_by_table:
            alters_by_table[tbl] = []
            
        alters_by_table[tbl].append(f"MODIFY COLUMN `{col}` Nullable({typ})")
        
    for tbl, alters in alters_by_table.items():
        alter_sql = f"ALTER TABLE default.`{tbl}` " + ", ".join(alters)
        print(f"Running: {alter_sql}")
        ch_query(alter_sql)
        print(f"Success for {tbl}")

if __name__ == '__main__':
    main()
