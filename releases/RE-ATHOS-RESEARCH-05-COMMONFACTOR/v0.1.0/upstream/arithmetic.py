from math import gcd
def common(a,b):
    return gcd(abs(a[0]-b[0]),abs(a[1]-b[1]))
