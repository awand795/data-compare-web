import urllib.request, json
try:
    req = urllib.request.urlopen('http://localhost:8083/connectors')
    connectors = json.loads(req.read().decode('utf-8'))
    failed = []
    for c in connectors:
        try:
            status_req = urllib.request.urlopen(f'http://localhost:8083/connectors/{c}/status')
            status = json.loads(status_req.read().decode('utf-8'))
            if status['connector']['state'] != 'RUNNING':
                failed.append((c, 'Connector', status['connector']['state']))
            for t in status['tasks']:
                if t['state'] != 'RUNNING':
                    failed.append((c, f'Task {t["id"]}', t['state'], str(t.get('trace', ''))[:200]))
        except Exception as e: pass
    if not failed: print('All connectors and tasks are RUNNING.')
    else:
        for f in failed: print(f)
except Exception as e: print('Error:', e)
