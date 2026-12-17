import socket

ports = [33557, 33621, 45301, 8081]

for p in ports:
    s = socket.socket()
    s.settimeout(1)
    res = s.connect_ex(("127.0.0.1", p))
    print(f"127.0.0.1:{p} -> {'OPEN' if res == 0 else 'CLOSED (' + str(res) + ')'}")
    s.close()

for p in ports:
    s = socket.socket()
    s.settimeout(1)
    res = s.connect_ex(("0.0.0.0", p))
    print(f"0.0.0.0:{p} -> {'OPEN' if res == 0 else 'CLOSED (' + str(res) + ')'}")
    s.close()
