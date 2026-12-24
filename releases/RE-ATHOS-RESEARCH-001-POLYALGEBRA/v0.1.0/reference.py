"""Independent exact power-basis oracle for the classroom identities."""
from fractions import Fraction as F
from math import comb
def power(a):
    n=len(a)-1;return [sum((F(a[i])*comb(n,i)*comb(n-i,k-i)*(-1)**(k-i) for i in range(k+1)),F(0)) for k in range(n+1)]
def pad(a,n):return a+[F(0)]*(n-len(a))
def add(a,b,sign=1):
    n=max(len(a),len(b));return [x+sign*y for x,y in zip(pad(a,n),pad(b,n))]
def product(a,b):
    p=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):p[i+j]+=x*y
    return p
def evaluate(a,t):return sum((x*t**i for i,x in enumerate(a)),F(0))
def integral(a,lo,hi):return sum((x*(hi**(i+1)-lo**(i+1))/(i+1) for i,x in enumerate(a)),F(0))
