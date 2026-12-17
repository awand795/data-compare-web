import subprocess
import shlex

def find_schema():
    sql = "SELECT table_schema FROM information_schema.tables WHERE table_name = 'trd_spb';"
    cmd = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c {shlex.quote(sql)}"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return out

print(find_schema())
