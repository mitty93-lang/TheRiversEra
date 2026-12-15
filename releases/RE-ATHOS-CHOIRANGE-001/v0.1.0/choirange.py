from fractions import Fraction as F
from itertools import combinations
import json,sys

def bounds(a,b,lo,hi):
    if len(a)!=4 or len(b)!=4 or min(a+b)<0 or sum(a)!=1 or sum(b)!=1 or not 0<=lo<=hi<=1:
        raise ValueError('invalid Bell probability vectors or interval')
    d=[y-x for x,y in zip(a,b)];ts={lo,hi}
    for i,j in combinations(range(4),2):
        if d[i]!=d[j]:
            t=(a[j]-a[i])/(d[i]-d[j])
            if lo<=t<=hi:ts.add(t)
    vals=[(max(F(0),max(x+t*v for x,v in zip(a,d))-F(1,2)),t) for t in ts]
    return min(vals),max(vals)

if __name__=='__main__':
    try:
        if len(sys.argv)!=2: raise ValueError('provide a JSON input')
        with open(sys.argv[1],'rb') as f: raw=f.read(4097)
        if len(raw)>4096: raise ValueError('input exceeds 4 KiB')
        c=json.loads(raw)
        def row(k):
            v=c[k]
            if not isinstance(v,list) or any(type(x) not in (int,str) or len(str(x))>24 for x in v):raise ValueError('use bounded rational lists')
            return list(map(F,v))
        a,b=bounds(row('a'),row('b'),*row('weight_b'))
        print(json.dumps(dict(minimum=dict(negativity=str(a[0]),weight=str(a[1])),maximum=dict(negativity=str(b[0]),weight=str(b[1]))),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
