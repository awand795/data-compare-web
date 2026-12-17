"""READ-ONLY: confirm last scheduler insert into test_target + stored last_run info."""
import urllib.request
import urllib.parse

CH_URL = "http://war.darkosuite.com:8123/"
CH_USER = "darkosync"
CH_PASS = "darkoSync9292"


def ch_q(sql):
    req = urllib.request.Request(CH_URL + "?query=" + urllib.parse.quote(sql))
    req.add_header("X-ClickHouse-User", CH_USER)
    req.add_header("X-ClickHouse-Key", CH_PASS)
    try:
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace").strip()
    except Exception as e:
        return f"ERROR: {e}"


print("== last queries touching test_target (incl. exceptions) ==")
print(ch_q("SELECT event_time, type, left(query, 400) AS q, left(exception, 500) AS exc FROM system.query_log WHERE query LIKE '%test_target%' ORDER BY event_time DESC LIMIT 12 FORMAT TSVWithNames"))
print()
print("== last failed INSERTs (any) ==")
print(ch_q("SELECT event_time, left(query, 400) AS q, left(exception, 500) AS exc FROM system.query_log WHERE type='QueryFinish' AND exception != '' ORDER BY event_time DESC LIMIT 10 FORMAT TSVWithNames"))
