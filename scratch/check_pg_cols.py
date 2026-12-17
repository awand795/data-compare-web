import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_schema = 'sch_erp_hr' AND table_name = 'mhs_pegawai_hr';
" """
out, _ = run_ssh(cmd)
print("Columns in sch_erp_hr.mhs_pegawai_hr:\n", out)

cmd2 = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_schema = 'sch_erp_hr' AND table_name = 'mhs_cabang_hr';
" """
out2, _ = run_ssh(cmd2)
print("Columns in sch_erp_hr.mhs_cabang_hr:\n", out2)
