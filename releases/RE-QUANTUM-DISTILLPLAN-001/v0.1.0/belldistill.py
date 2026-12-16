"""Exact offline Bell recurrence purification and postselection accounting."""
from fractions import Fraction as F
from itertools import product
import sys,json

def step(a,b):
    v=[F(0)]*4
    for i,j in product(range(4),repeat=2):
        if i&1==j&1:v[(i&1)|((i^j)&2)]+=a[i]*b[j]
    yield_ = sum(v)
    return yield_,[u/yield_ for u in v] if yield_ else None

def solve(c):
    if not isinstance(c,dict) or set(c)!={'first','second','rounds'}:raise ValueError('unexpected keys')
    def dist(k):
        v=c[k]
        if not isinstance(v,list) or len(v)!=4 or any(type(x) not in (int,str) or len(str(x))>20 for x in v):raise ValueError('expected four bounded exact fractions')
        r=list(map(F,v))
        if min(r)<0 or sum(r)!=1:raise ValueError('invalid distribution')
        return r
    a,b=dist('first'),dist('second');n=c['rounds']
    if type(n)!=int or not 1<=n<=5:raise ValueError('rounds must be integer 1–5')
    rows=[];cost=F(1)
    for j in range(1,n+1):
        y,d=step(a,b)
        if not y:
            rows.append(dict(round=j,acceptance='0',conditional=None));break
        cost*=2/y
        rows.append(dict(round=j,acceptance=str(y),conditional_bell=list(map(str,d)),teleportation_fidelity=str((1+2*d[0])/3),expected_input_pairs_per_output=str(cost)))
        a=b=d
    return rows
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:raw=f.read(8193)
        if len(raw)>8192:raise ValueError('input exceeds 8 KiB')
        print(json.dumps(solve(json.loads(raw)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
