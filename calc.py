import datetime

def calc(y, m, d):
    # approximate seconds from 1970
    years = y - 1970
    days = years * 365.25 + (m-1)*30 + d
    return days * 86400

print("55713:", calc(55713, 8, 12))
print("55074:", calc(55074, 12, 24))
