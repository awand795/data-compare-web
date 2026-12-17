import subprocess

def check_pg():
    sql = "SELECT count(*) FROM sch_erp_inventory.trd_spb;"
    cmd = f"PGPASSWORD='MknJakarta' psql -h mkndarkoerpdb.cr1lxyris7tn.ap-southeast-1.rds.amazonaws.com -p 8832 -U dbadmin -d mkndarkoerp -t -A -c '{sql}'"
    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8').strip()
    return out

print(check_pg())
