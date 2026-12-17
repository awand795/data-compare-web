import subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

remote_code = r'''import subprocess

cmd = "docker exec darkosync-backend ssh -o StrictHostKeyChecking=no -i /tmp/key_1781690258984.pem -p 8822 antoni@18.136.130.100 'nc -zv mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com 8832 || timeout 3 bash -c \"cat < /dev/null > /dev/tcp/mbidarkopos.cqqo8mmvxrgg.ap-southeast-1.rds.amazonaws.com/8832\" && echo TCP_PORT_IS_OPEN || echo TCP_PORT_FAILED'"
p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
print("=== BASTION -> RDS CONNECTIVITY ===")
print("STDOUT:", p.stdout)
print("STDERR:", p.stderr)
'''

cmd = [
    "ssh", "-i", r"C:\Users\awand\Downloads\awanda.pem",
    "-p", "8822", "-o", "StrictHostKeyChecking=no",
    "awanda@94.237.69.119",
    "python3 -"
]

res = subprocess.run(cmd, input=remote_code, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(res.stdout)
