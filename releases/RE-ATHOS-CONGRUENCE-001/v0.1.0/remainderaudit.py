"""Solve finite generalized integer congruences and expose inconsistent merges."""
from math import gcd
import json,sys

def solve(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=100:raise ValueError('expected 1 to 100 congruences')
    a,m=0,1
    for i,row in enumerate(rows,1):
        if not isinstance(row,list) or len(row)!=2 or any(type(x) is not int or abs(x)>10**18 for x in row) or row[1]<=0:
            raise ValueError('expected [residue,positive modulus] integer pairs')
        b,n=row
        g=gcd(m,n);d=b-a
        if d%g:
            return {'status':'inconsistent','row':i,'gcd':g,'difference_mod_gcd':d%g}
        reduced=n//g
        t=0 if reduced==1 else (d//g*pow(m//g,-1,reduced))%reduced
        a+=m*t;m*=reduced
        a%=m
    return {'status':'solved','least_nonnegative':a,'period':m}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: remainderaudit.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(20001)
        if len(r)>20000:raise ValueError('input too large')
        v=solve(json.loads(r))
        print(json.dumps(v,sort_keys=True))
        return 1 if v['status']=='inconsistent' else 0
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
