"""Final sweep: any input format that can populate a JSON column on this server?"""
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


print(ch_post("DROP TABLE IF EXISTS zz_t", ""))
print(ch_post("CREATE TABLE zz_t (id UInt32, data JSON) ENGINE = MergeTree() ORDER BY id", ""))

print("== JSONObjectEachRow (row wrapped) ==")
print(ch_post("INSERT INTO zz_t FORMAT JSONObjectEachRow",
              '{"row1": {"id": 1, "data": {"nama": "Budi", "umur": 30}}}\n'))

print("== JSONCompactEachRow ==")
print(ch_post("INSERT INTO zz_t FORMAT JSONCompactEachRow",
              '[1, {"nama": "Budi", "umur": 30}]\n'))

print("== JSONEachRow, data as scalar string value (quoted) ==")
print(ch_post("INSERT INTO zz_t FORMAT JSONEachRow",
              '{"id": 2, "data": "{\\"nama\\": \\"Siti\\"}"}\n'))

print("rows:", ch_q("SELECT count() FROM zz_t"))
print("data:", ch_q("SELECT id, toString(data) FROM zz_t FORMAT TSV"))
print(ch_post("DROP TABLE IF EXISTS zz_t", ""))

print()
print("== String column sanity: quoted string + JSONExtract query ==")
print(ch_post("DROP TABLE IF EXISTS zz_s", ""))
print(ch_post("CREATE TABLE zz_s (id UInt32, data String) ENGINE = MergeTree() ORDER BY id", ""))
print(ch_post("INSERT INTO zz_s FORMAT JSONEachRow",
              '{"id": 1, "data": "{\\"kode_perusahaan\\": \\"P001\\", \\"kode_cabang\\": \\"C002\\"}"}\n'))
print("rows:", ch_q("SELECT count() FROM zz_s"))
print("extract:", ch_q("SELECT JSONExtractString(data, 'kode_perusahaan'), JSONExtractString(data, 'kode_cabang') FROM zz_s FORMAT TSV"))
print(ch_post("DROP TABLE IF EXISTS zz_s", ""))
