import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

print("=== CREATE MV mv_ms_pegawai_hr_cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "SHOW CREATE TABLE dw_erp.mv_ms_pegawai_hr_cdc_p001_ssi_erp_sch_erp_hr_mhs_pegawai_hr FORMAT TabSeparated;" """
out, _ = run_ssh(cmd)
print(out)

print("=== CREATE MV mv_ms_pegawai_hr_cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang_hr ===")
cmd = """clickhouse-client --password 'click!EnergyData@202608' --query "SHOW CREATE TABLE dw_erp.mv_ms_pegawai_hr_cdc_p001_ssi_erp_sch_erp_hr_mhs_cabang_hr FORMAT TabSeparated;" """
out, _ = run_ssh(cmd)
print(out)
