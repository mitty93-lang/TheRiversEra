from fractions import Fraction as F
from math import gcd

def band_stride(cover, lower, upper, stride):
    """Exact confidence and worst witness among lower+j*stride <= upper."""
    if any(type(x)!=int or x<1 for x in (cover,lower,upper,stride)) or lower>upper:
        raise ValueError("positive integer inputs and ordered bounds required")
    period=cover//gcd(cover,stride)
    n=min(period,(upper-lower)//stride+1)
    return min((F(b//cover,b),b) for b in (lower+i*stride for i in range(n)))

def all_future_stride(cover, lower, stride):
    if any(type(x)!=int or x<1 for x in (cover,lower,stride)):
        raise ValueError("positive integer inputs required")
    return band_stride(cover,lower,lower+(cover//gcd(cover,stride)-1)*stride,stride)
