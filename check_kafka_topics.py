import subprocess

cmd = ['/opt/kafka/bin/kafka-topics.sh', '--bootstrap-server', 'localhost:9092', '--list']
res = subprocess.run(cmd, capture_output=True, text=True)
topics = res.stdout.strip().split('\n')
barang_topics = [t for t in topics if 'mhs_barang' in t]
print('=== Kafka Topics for mhs_barang ===')
for t in barang_topics:
    print(t)

