import urllib.request, json
try:
    req = urllib.request.urlopen("http://localhost:8080/api/connections")
    data = json.loads(req.read())
    for c in data:
        print(c.get("id"), c.get("name"), c.get("useSsh"))
except Exception as e:
    print(e)
