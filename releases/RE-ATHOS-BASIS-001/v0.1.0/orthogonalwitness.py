"""Construct exact monic polynomials orthogonal in the uniform integral."""
from fractions import Fraction as F
import json,re,sys
def n(x):
    if type(x) is int and abs(x)<10**12:return F(x)
    if isinstance(x,str) and len(x)<=24 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('expected rational endpoint')
def audit(d):
    if not isinstance(d,dict) or set(d)!={'interval','max_degree'} or not isinstance(d['interval'],list) or len(d['interval'])!=2 or type(d['max_degree']) is not int or not 0<=d['max_degree']<=12:
        raise ValueError('expected two interval endpoints and degree 0 to 12')
    a,b=map(n,d['interval'])
    if a>=b:raise ValueError('interval must have positive width')
    k=d['max_degree']
    moments=[(b**i-a**i)/i for i in range(1,2*k+2)]
    def dot(p,q):return sum(x*y*moments[i+j] for i,x in enumerate(p) for j,y in enumerate(q))
    basis=[]; norms=[]; out=[]
    for j in range(k+1):
        p=[F(0)]*j+[F(1)]
        for q,v in zip(basis,norms):
            z=dot(p,q)/v
            for i,x in enumerate(q):p[i]-=z*x
        v=dot(p,p)
        basis.append(p);norms.append(v)
        out.append({'degree':j,'coefficients':list(map(str,p)),'integral_square':str(v)})
    return {'basis':out}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: orthogonalwitness.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(8193)
        if len(r)>8192:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
