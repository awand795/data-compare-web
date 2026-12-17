import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', 'ssh-keys/awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

def run_mbi_pg(sql):
    cmd = f"""PGPASSWORD='PosMedan' psql -h 127.0.0.1 -p 35190 -U dbadmin -d mbidarkopos -t -A -c "{sql}" """
    out, err = run_ssh(cmd)
    if "Connection refused" in err or not out.strip():
        # Fallback to direct RDS
        cmd = f"""PGPASSWORD='PosMedan' psql -h mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mbidarkopos -t -A -c "{sql}" """
        out, err = run_ssh(cmd)
    return out.strip()

def run_ch(sql):
    cmd = f"""clickhouse-client --password 'click!EnergyData@202608' --query "{sql}" """
    out, _ = run_ssh(cmd)
    return out.strip()

print("Checking TR-PENJUALAN-DETAIL...")
q_pg = "SELECT count(1) FROM sch_erp_inventory.trd_penjualan a WHERE EXTRACT(YEAR FROM a.tgl_ord_jl) >= 2023;"
q_ch = "SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201';"

pg_count = run_mbi_pg(q_pg)
ch_count = run_ch(q_ch)
print(f"PG count (>=2023): {pg_count}")
print(f"CH count (total v_trd_penjualan P201): {ch_count}")

# Check if there are records in CH with toYear < 2023 or null
q_ch_old = "SELECT count() FROM dw_erp.v_trd_penjualan WHERE kode_perusahaan = 'P201' AND (toYear(tgl_ord_jl) < 2023 OR isNull(tgl_ord_jl));"
ch_old = run_ch(q_ch_old)
print(f"CH count (<2023 or null): {ch_old}")
