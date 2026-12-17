import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')

# Execute ALTER PUBLICATION
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
ALTER PUBLICATION pub_slot_p001_ssi_erp_shared ADD TABLE sch_erp_system.mhs_langganan, sch_erp_system.mhd_langganan_group, sch_erp_system.mhm_langganan_group;
" """
out, err = run_ssh(cmd)
print("ALTER PUBLICATION output:\n", out)
if err: print("ALTER PUBLICATION err:\n", err)

# Verify
cmd2 = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c "
SELECT tablename FROM pg_publication_tables WHERE pubname = 'pub_slot_p001_ssi_erp_shared' AND tablename LIKE '%langganan%' ORDER BY tablename;
" """
out2, _ = run_ssh(cmd2)
print("Updated publication tables:\n", out2)
