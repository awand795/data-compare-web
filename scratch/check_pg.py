import subprocess, json, sys

sys.stdout.reconfigure(encoding='utf-8')

data = json.load(open('connections.json', encoding='utf-16'))
print("=== CONNECTIONS.JSON ===")
for c in data:
    print(c.get('id'), "|", c.get('name'), "|", c.get('database'), "|", c.get('host'), "|", c.get('port'))

code = '''
import psycopg2

conn = psycopg2.connect(
    host="127.0.0.1", port=8832, dbname="data_setting_sync",
    user="postgres", password="postgre!PowerData@202608"
)
conn.autocommit = True
cur = conn.cursor()

create_view_sql = """
CREATE OR REPLACE VIEW sch_sync.v_test_notifikasi AS
SELECT 
    'TEST-NOTIF'::VARCHAR(50) AS kode_notifikasi,
    'P001'::VARCHAR(20) AS kode_cabang,
    'TRX-2026-0001'::VARCHAR(50) AS no_tran,
    'USR-001'::VARCHAR(50) AS user_id,
    'Awanda'::VARCHAR(100) AS user_name,
    '6282362851796'::VARCHAR(30) AS user_hp,
    E'🔔 *UJI COBA NOTIFIKASI TELEGRAM DARKOSYNC*\\nHalo Awanda (@adnawaa1),\\n\\nIni adalah pesan uji coba pengiriman notifikasi otomatis dari View:\\n• Database: Postgre-DW (data_setting_sync)\\n• Schema: sch_sync\\n• View: v_test_notifikasi\\n• Cabang: P001 (SSI)\\n• Status: Berhasil Terkoneksi ✅'::TEXT AS pesan
UNION ALL
SELECT 
    'DAILY-REPORT-SALES'::VARCHAR(50) AS kode_notifikasi,
    'MBI'::VARCHAR(20) AS kode_cabang,
    'TRX-2026-0002'::VARCHAR(50) AS no_tran,
    'USR-002'::VARCHAR(50) AS user_id,
    'Awanda'::VARCHAR(100) AS user_name,
    '6282362851796'::VARCHAR(30) AS user_hp,
    E'📊 *LAPORAN HARIAN PENJUALAN (DEMO)*\\nHalo Awanda,\\n\\nRingkasan penjualan harian cabang MBI:\\n• Total Transaksi: 142 Struk\\n• Omset Harian: Rp 45.820.000\\n• Periode: 12 Oktober 2026\\n\\nNotifikasi ini siap dikirimkan secara otomatis via Darkosync Scheduler. 🚀'::TEXT AS pesan;
"""

cur.execute(create_view_sql)
print("View created successfully!")

cur.execute("SELECT * FROM sch_sync.v_test_notifikasi;")
rows = cur.fetchall()
print(f"Verified view has {len(rows)} rows:")
for r in rows:
    print(r)
'''

cmd = [
    "ssh", "-i", "ssh-keys/awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)

