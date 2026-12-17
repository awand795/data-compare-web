"""Isolate why the JSON type rejects both object and string values via JSONEachRow."""
import urllib.request
import urllib.parse
import urllib.error

CH = "http://war.darkosuite.com:8123/"
USER, PASS = "darkosync", "darkoSync9292"


def ch_post(query, body="", settings=""):
    url = CH + "?query=" + urllib.parse.quote(query) + ("&" + settings if settings else "")
    req = urllib.request.Request(url, data=body.encode("utf-8"), method="POST")
    req.add_header("X-ClickHouse-User", USER)
    req.add_header("X-ClickHouse-Key", PASS)
    try:
        r = urllib.request.urlopen(req, timeout=30)
        return r.status, r.read().decode("utf-8", "replace")[:400]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:1000]
    except Exception as e:
        return -1, str(e)[:400]


def ch_q(sql):
    req = urllib.request.Request(CH + "?query=" + urllib.parse.quote(sql))
    req.add_header("X-ClickHouse-User", USER)
    req.add_header("X-ClickHouse-Key", PASS)
    try:
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")[:2000]
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read().decode('utf-8','replace')[:500]}"
    except Exception as e:
        return f"ERR {str(e)[:300]}"


print("== server input_format settings (users/default) ==")
print(ch_q("SELECT name, value FROM system.settings WHERE name LIKE '%input_format_json%' OR name LIKE '%input_format%read%' OR name LIKE '%json%' FORMAT TSV"))

print("\n== exact documented example: JSONEachRow raw object, no settings ==")
print(ch_post("DROP TABLE IF EXISTS zz_test_json", ""))
print(ch_post("CREATE TABLE zz_test_json (id UInt32, data JSON) ENGINE = MergeTree() ORDER BY id", ""))
print(ch_post("INSERT INTO zz_test_json FORMAT JSONEachRow", '{"id": 1, "data": {"nama": "Budi", "umur": 30}}\n'))
print("rows:", ch_q("SELECT count() FROM zz_test_json"))

print("\n== JSONObjectEachRow raw object ==")
print(ch_post("INSERT INTO zz_test_json FORMAT JSONObjectEachRow", '{"id": 2, "data": {"nama": "Siti", "umur": 25}}\n'))
print("rows:", ch_q("SELECT count() FROM zz_test_json"))

print("\n== JSONEachRow with input_format_json_read_objects_as_strings=1 ==")
print(ch_post("INSERT INTO zz_test_json FORMAT JSONEachRow", '{"id": 3, "data": {"nama": "Agus", "umur": 40}}\n',
              "input_format_json_read_objects_as_strings=1"))
print("rows:", ch_q("SELECT count() FROM zz_test_json"))
print("data:", ch_q("SELECT id, data FROM zz_test_json FORMAT TSV"))

print("\n== CAST tests ==")
print("cast string->JSON:", ch_q("SELECT CAST('{\"a\":1}' AS JSON)"))
print("cast object parse:", ch_q("SELECT parseJSON('{\"a\":1}')"))

print("\n== cleanup ==")
print(ch_post("DROP TABLE IF EXISTS zz_test_json", ""))
