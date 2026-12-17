import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

def run_ch(sql):
    cmd = f"""clickhouse-client --password 'click!EnergyData@202608' --query "{sql}" """
    out, err = run_ssh(cmd)
    return out.strip()

def run_mbi_pg(sql):
    cmd = f"""PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c "{sql}" """
    out, err = run_ssh(cmd)
    return out.strip()

print("Comparing day by day for 2026-09:")
for d in range(1, 16):
    date_str = f"2026-09-{d:02d}"
    pg_sql = f"SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE a.tgl_ord_jl = '{date_str}';"
    ch_sql = f"SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' AND tgl_ord_jl = '{date_str}';"
    pg_c = int(run_mbi_pg(pg_sql) or 0)
    ch_c = int(run_ch(ch_sql) or 0)
    diff = ch_c - pg_c
    if diff != 0:
        print(f"*** {date_str}: PG={pg_c}, CH={ch_c}, Diff={diff} ***")
    else:
        print(f"{date_str}: PG={pg_c}, CH={ch_c}, Diff=0")
