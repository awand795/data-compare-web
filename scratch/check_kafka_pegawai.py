import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== Check Kafka Topics related to SSI langganan & pegawai ===")
cmd = "/opt/kafka_2.13-3.7.1/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --list | grep -E 'p001_ssi.*(langganan|pegawai)'"
out, _ = run_ssh(cmd)
print("Topics found:\n", out)

print("=== Check Offsets of these topics ===")
for t in out.strip().split("\n"):
    t = t.strip()
    if t:
        c = f"/opt/kafka_2.13-3.7.1/bin/kafka-run-class.sh kafka.tools.GetOffsetShell --bootstrap-server 127.0.0.1:9092 --topic {t} --time -1"
        res, _ = run_ssh(c)
        print(f"Topic {t} offset: {res.strip()}")
