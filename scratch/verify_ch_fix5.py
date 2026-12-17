"""Test allow_simdjson=0 as the fix for broken JSON parsing on this server."""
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
        return e.code, e.read().decode("utf-8", "replace")[:800]
    except Exception as e:
        return -1, str(e)[:400]


def ch_q(sql, settings=""):
    url = CH + "?query=" + urllib.parse.quote(sql) + ("&" + settings if settings else "")
    req = urllib.request.Request(url)
    req.add_header("X-ClickHouse-User", USER)
    req.add_header("X-ClickHouse-Key", PASS)
    try:
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")[:1500]
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read().decode('utf-8','replace')[:600]}"
    except Exception as e:
        return f"ERR {str(e)[:300]}"


print("== 1) JSONExtractString with allow_simdjson=0 ==")
print(ch_q("SELECT JSONExtractString('{\"a\":\"x\",\"b\":1}', 'a') FORMAT TSV", "allow_simdjson=0"))

print("\n== 2) CAST(string, JSON) with allow_simdjson=0 ==")
print(ch_q("SELECT CAST('{\"a\":1}' AS JSON) FORMAT TSV", "allow_simdjson=0"))

print("\n== 3) JSON column + raw object INSERT with allow_simdjson=0 ==")
print(ch_post("DROP TABLE IF EXISTS zz_t", ""))
print(ch_post("CREATE TABLE zz_t (id UInt32, data JSON) ENGINE = MergeTree() ORDER BY id", ""))
print(ch_post("INSERT INTO zz_t FORMAT JSONEachRow",
              '{"id": 1, "data": {"nama": "Budi", "umur": 30}}\n',
              "allow_simdjson=0"))
print("rows:", ch_q("SELECT count() FROM zz_t", "allow_simdjson=0"))
print("data:", ch_q("SELECT id, toString(data) FROM zz_t FORMAT TSV", "allow_simdjson=0"))
print(ch_post("DROP TABLE IF EXISTS zz_t", ""))

print("\n== 4) JSON column + raw object with allow_simdjson=0 + scheduler URL settings ==")
print(ch_post("DROP TABLE IF EXISTS zz_t", ""))
print(ch_post("CREATE TABLE zz_t (seq UInt64, kode_data String, detail_data JSON, input_by String DEFAULT 'darkosync', input_dt DateTime64(3) DEFAULT now64(3)) ENGINE = MergeTree() ORDER BY seq", ""))
print(ch_post("INSERT INTO zz_t (kode_data, detail_data, input_by, input_dt) FORMAT JSONEachRow",
              '{"kode_data":"API_KODE_V1","detail_data":{"kode_perusahaan":"P001","kode_cabang":"C002"},"input_by":"darkosync","input_dt":"2026-08-05T07:30:00.123Z"}\n',
              "allow_simdjson=0&async_insert=0&date_time_input_format=best_effort&input_format_null_as_default=1"
              "&input_format_json_read_numbers_as_strings=1&input_format_json_try_infer_numbers_from_strings=1"
              "&input_format_json_defaults_for_missing_elements_in_named_tuple=1"
              "&input_format_json_infer_incomplete_types_as_strings=1"))
print("rows:", ch_q("SELECT count() FROM zz_t", "allow_simdjson=0"))
print("data:", ch_q("SELECT kode_data, toString(detail_data) FROM zz_t FORMAT TSV", "allow_simdjson=0"))
print(ch_post("DROP TABLE IF EXISTS zz_t", ""))
