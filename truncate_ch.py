import urllib.request, urllib.parse, json

def q(query):
    req = urllib.request.Request('http://localhost:8123/?default_format=JSON', data=query.encode('utf-8'))
    req.add_header('X-ClickHouse-User', 'darkosync')
    req.add_header('X-ClickHouse-Key', 'darkoSync9292')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

res = q("SELECT database, table FROM system.tables WHERE database NOT IN ('system', 'INFORMATION_SCHEMA', 'information_schema')")
for row in res['data']:
    db = row['database']
    tb = row['table']
    if tb.startswith('.inner'): continue
    query = f"TRUNCATE TABLE {db}.{tb}"
    print(f"Executing: {query}")
    try:
        q(query)
    except Exception as e:
        print(f"Failed: {e}")
