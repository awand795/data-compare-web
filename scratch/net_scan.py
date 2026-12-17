import socket

hosts = ["backend", "tasks.backend", "darkosync-backend", "darkosync_backend", "172.21.0.1"]
ports = [33557, 33621, 45301, 8081]

for h in hosts:
    try:
        ip = socket.gethostbyname(h)
        print(f"Host '{h}' resolves to {ip}")
        for p in ports:
            s = socket.socket()
            s.settimeout(1)
            res = s.connect_ex((ip, p))
            if res == 0:
                print(f"  --> Port {p} on {ip} is OPEN!")
            s.close()
    except Exception as e:
        print(f"Host '{h}' resolution failed: {e}")
