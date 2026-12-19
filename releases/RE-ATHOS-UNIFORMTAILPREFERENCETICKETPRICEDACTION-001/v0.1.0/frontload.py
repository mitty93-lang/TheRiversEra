from math import gcd
def offsets(k,s,e,a):
 return {j*e+s*(sum(a[:max(0,j-1)])+t) for j in range(len(a)+2) for t in range(k//gcd(k,s))}
def earliest(k,s,e,a,low):
 d=offsets(k,s,e,a)
 return next(n for n in range(low,10*k+low+1) if all(10*k*((n+x)//k)>=9*(n+x) for x in d))
