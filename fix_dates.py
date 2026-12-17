import urllib.request, urllib.parse, json

def q(query):
    req = urllib.request.Request('http://localhost:8123/?default_format=JSON', data=query.encode('utf-8'))
    req.add_header('X-ClickHouse-User', 'darkosync')
    req.add_header('X-ClickHouse-Key', 'darkoSync9292')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

res = q("SELECT database, table, name FROM system.columns JOIN system.tables USING (database, table) WHERE type LIKE 'DateTime64(3%' AND engine = 'ReplacingMergeTree' AND database NOT IN ('system', 'INFORMATION_SCHEMA')")
for row in res['data']:
    db = row['database']
    tb = row['table']
    col = row['name']
    query = f"ALTER TABLE {db}.{tb} UPDATE {col} = toDateTime64(toUnixTimestamp64Milli({col})/1000, 3) WHERE toYear({col}) > 2100"
    print(f"Executing: {query}")
    try:
        q(query)
    except Exception as e:
        print(f"Failed: {e}")
