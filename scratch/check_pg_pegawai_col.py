import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
\d sch_erp_hr.mhs_pegawai_hr
" """
out, _ = run_ssh(cmd)
print("PostgreSQL sch_erp_hr.mhs_pegawai_hr schema:\n", out)

cmd2 = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT kode_perusahaan, count(*) 
FROM sch_erp_hr.mhs_pegawai_hr 
GROUP BY kode_perusahaan;
" """
out2, _ = run_ssh(cmd2)
print("PostgreSQL breakdown by kode_perusahaan:\n", out2)
