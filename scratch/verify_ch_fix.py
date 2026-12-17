"""Verify the ApiSchedulerService fix against the real ClickHouse.
Creates throwaway tables, tests payload formats, then drops them."""
import urllib.request
import urllib.parse
import urllib.error
import json
import datetime

CH = "http://war.darkosuite.com:8123/"
USER, PASS = "darkosync", "darkoSync9292"

SETTINGS = ("async_insert=0&date_time_input_format=best_effort&input_format_null_as_default=1"
            "&input_format_json_read_numbers_as_strings=1&input_format_json_try_infer_numbers_from_strings=1"
            "&input_format_json_defaults_for_missing_elements_in_named_tuple=1"
            "&input_format_json_infer_incomplete_types_as_strings=1")


def ch_post(query, body):
    url = CH + "?query=" + urllib.parse.quote(query) + "&" + SETTINGS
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
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")[:2000]
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read().decode('utf-8','replace')[:500]}"
    except Exception as e:
        return f"ERR {str(e)[:300]}"


record = {"kode_perusahaan": "P001", "kode_cabang": "C002"}
input_dt = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")

# Exact payloads the Java code produces
body_json_ok = json.dumps({"kode_data": "API_KODE_V1", "detail_data": record, "input_by": "darkosync", "input_dt": input_dt}) + "\n"
body_json_old = json.dumps({"kode_data": "API_KODE_V1", "detail_data": json.dumps(record), "input_by": "darkosync", "input_dt": input_dt}) + "\n"

print("== create scratch tables (POST) ==")
print(ch_post("DROP TABLE IF EXISTS zz_verify_json", ""))
print(ch_post("DROP TABLE IF EXISTS zz_verify_string", ""))
print(ch_post("CREATE TABLE zz_verify_json (seq UInt64, kode_data String, detail_data JSON, input_by String DEFAULT 'darkosync', input_dt DateTime64(3) DEFAULT now64(3)) ENGINE = Memory", ""))
print(ch_post("CREATE TABLE zz_verify_string (seq UInt64, kode_data String, detail_data String, input_by String DEFAULT 'darkosync', input_dt DateTime64(3) DEFAULT now64(3)) ENGINE = Memory", ""))

print("\n== TEST 1: JSON column + RAW OBJECT (new fix) ==")
print(ch_post("INSERT INTO zz_verify_json (kode_data, detail_data, input_by, input_dt) FORMAT JSONEachRow", body_json_ok))

print("\n== TEST 2: JSON column + QUOTED STRING (old bug) ==")
print(ch_post("INSERT INTO zz_verify_json (kode_data, detail_data, input_by, input_dt) FORMAT JSONEachRow", body_json_old))

print("\n== TEST 3: String column + QUOTED STRING (still works) ==")
print(ch_post("INSERT INTO zz_verify_string (kode_data, detail_data, input_by, input_dt) FORMAT JSONEachRow", body_json_old))

print("\n== results ==")
print("rows zz_verify_json:", ch_q("SELECT count() FROM zz_verify_json"))
print("sample zz_verify_json:", ch_q("SELECT kode_data, toString(detail_data) FROM zz_verify_json FORMAT TSV"))
print("rows zz_verify_string:", ch_q("SELECT count() FROM zz_verify_string"))

print("\n== cleanup ==")
print(ch_post("DROP TABLE IF EXISTS zz_verify_json", ""))
print(ch_post("DROP TABLE IF EXISTS zz_verify_string", ""))
