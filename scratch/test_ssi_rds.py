import subprocess
import base64

def run_ssh(cmd):
    full_cmd = ['ssh', '-i', r'C:\Users\awand\Downloads\awanda.pem', '-p', '8822', '-o', 'StrictHostKeyChecking=no', 'awanda@94.237.69.119', cmd]
    res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return res.stdout, res.stderr

raw_pw = base64.b64decode('U3NpSmFrYXJ0YQ==').decode('utf-8')
print("Decoded password:", raw_pw)

# Test connection to SSI PostgreSQL
cmd = f"""PGPASSWORD='{raw_pw}' psql -h ssidarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d ssidarkoerp -c 'SELECT current_database(), now();' """
out, err = run_ssh(cmd)
print("SSI PG output:\n", out)
if err: print("SSI PG err:\n", err)
