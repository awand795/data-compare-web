import subprocess

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

cmd = """PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -c "
SELECT pubname, schemaname, tablename 
FROM pg_publication_tables 
WHERE tablename LIKE '%langganan%' OR tablename LIKE '%pegawai%';
" """
out, _ = run_ssh(cmd)
print("MKN Publications:\n", out)
