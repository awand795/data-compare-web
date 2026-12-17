import subprocess

def run_ch(q):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", q], capture_output=True, text=True)
    return p.stdout.strip(), p.stderr.strip()

out, err = run_ch("""
DROP TABLE IF EXISTS default.test_tz;
CREATE TABLE default.test_tz (
    id UInt64,
    dt Nullable(DateTime64(3))
) ENGINE = MergeTree() ORDER BY id;

INSERT INTO default.test_tz VALUES (1, 1789125073.257);
""")
print("Init:", out, err)

val1, _ = run_ch("SELECT dt FROM default.test_tz;")
print("Before alter (no tz):", val1)

out_alt, err_alt = run_ch("ALTER TABLE default.test_tz MODIFY COLUMN dt Nullable(DateTime64(3, 'UTC'));")
print("Alter result:", out_alt, err_alt)

val2, _ = run_ch("SELECT dt FROM default.test_tz;")
print("After alter ('UTC'):", val2)

run_ch("DROP TABLE IF EXISTS default.test_tz;")
