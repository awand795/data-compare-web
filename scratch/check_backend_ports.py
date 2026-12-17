import socket

ports = [33557, 33621, 45301, 44353, 39157, 46053]
for p in ports:
    s = socket.socket()
    s.settimeout(2)
    res = s.connect_ex(("backend", p))
    print(f"Port {p}: {'OPEN' if res == 0 else 'CLOSED (' + str(res) + ')'}")
