import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

script = """
python3 -c "
import subprocess

def run_pg(q):
    return subprocess.check_output(f'''PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c \\\"{q}\\\" ''', shell=True, text=True).strip()

items = [
    ('SO12G0226002892', 'FJ12G022600002798', '2021503056019', '01'),
    ('SO12G0226002892', 'FJ12G022600002798', '2021504074012', '01'),
    ('SO12G0226002892', 'FJ12G022600002798', '2022104056019', '01'),
    ('SO12G0226002928', 'FJ12G022600002810', '12251KVY901', '01'),
    ('SO12G0226002928', 'FJ12G022600002810', '12391KZR600', '01'),
    ('SO12G0226002928', 'FJ12G022600002810', '52400K81N11', '01'),
    ('SO12R0226004341', 'FJ12R022600004324', '23411K81N00', '01'),
    ('SO12R0226004341', 'FJ12R022600004324', '23421K1AN80', '01'),
    ('SO12R0226004356', 'FJ12R022600004339', 'SHAX7-08L', '01'),
    ('SO14R0126005607', 'FJ14R012600008327', '35141K59A71', '01'),
    ('SO14R0226003846', 'FJ14R022600004534', '22204KWB603', '01'),
]

conds = ' OR '.join([f\\\"(no_ord_jl = '{o}' AND no_proses_jl = '{p}' AND kode_barang = '{b}' AND kode_status_jual = '{s}')\\\" for o, p, b, s in items])
q = f\\\"SELECT count(1) FROM sch_erp_inventory.trd_penjualan WHERE {conds};\\\"
out = run_pg(q)
print('Found in PG:', out)
"
"""

out, err = run_ssh(script)
print(out)
if err:
    print("ERR:", err)
