import socket

ports = [33947, 33557, 33621, 45301]
for p in ports:
    s = socket.socket()
    s.settimeout(2)
    res = s.connect_ex(("tasks.backend", p))
    print(f"tasks.backend:{p} -> {'OPEN' if res == 0 else 'CLOSED (' + str(res) + ')'}")
    s.close()
