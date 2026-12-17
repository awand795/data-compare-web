"""Decisive: override read_objects_as_strings=0 and insert raw object into JSON column."""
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
        return e.code, e.read().decode("utf-8", "replace")[:900]
    except Exception as e:
        return -1, str(e)[:400]


def ch_q(sql):
    req = urllib.request.Request(CH + "?query=" + urllib.parse.quote(sql))
    req.add_header("X-ClickHouse-User", USER)
    req.add_header("X-ClickHouse-Key", PASS)
    try:
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")[:1500]
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read().decode('utf-8','replace')[:400]}"
    except Exception as e:
        return f"ERR {str(e)[:300]}"


print("== which json input settings differ from default (=changed) ==")
print(ch_q("SELECT name, value FROM system.settings WHERE name LIKE 'input_format_json%' AND changed=1 FORMAT TSV"))

print("\n== A) override read_objects_as_strings=0 + raw object ==")
print(ch_post("DROP TABLE IF EXISTS zz_test_json", ""))
print(ch_post("CREATE TABLE zz_test_json (id UInt32, data JSON) ENGINE = MergeTree() ORDER BY id", ""))
print(ch_post("INSERT INTO zz_test_json FORMAT JSONEachRow",
              '{"id": 1, "data": {"nama": "Budi", "umur": 30}}\n',
              "input_format_json_read_objects_as_strings=0"))
print("rows:", ch_q("SELECT count() FROM zz_test_json"))
print("data:", ch_q("SELECT id, data FROM zz_test_json FORMAT TSV"))

print("\n== B) override read_objects_as_strings=0 + exact scheduler URL settings + raw object ==")
print(ch_post("INSERT INTO zz_test_json FORMAT JSONEachRow",
              '{"id": 2, "data": {"kode_perusahaan": "P001", "kode_cabang": "C002"}}\n',
              "async_insert=0&date_time_input_format=best_effort&input_format_null_as_default=1"
              "&input_format_json_read_numbers_as_strings=1&input_format_json_try_infer_numbers_from_strings=1"
              "&input_format_json_defaults_for_missing_elements_in_named_tuple=1"
              "&input_format_json_infer_incomplete_types_as_strings=1"
              "&input_format_json_read_objects_as_strings=0"))
print("rows:", ch_q("SELECT count() FROM zz_test_json"))
print("data:", ch_q("SELECT id, toString(data) FROM zz_test_json FORMAT TSV"))

print("\n== cleanup ==")
print(ch_post("DROP TABLE IF EXISTS zz_test_json", ""))
