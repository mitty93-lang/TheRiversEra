"""Exact rational moments of closed piecewise cubic Bézier paths."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import re

def rational(v):
    if type(v) is int and abs(v) < 10**80:
        return F(v)
    if isinstance(v, str) and len(v) <= 80 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?', v):
        return F(v)
    raise ValueError('coordinates must be integers or quoted exact rationals')

def poly(values):
    a,b,c,d=values
    return a,3*(b-a),3*(a-2*b+c),-a+3*b-3*c+d

def mul(p,q):
    result=[F(0)]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):
            result[i+j]+=a*b
    return result

def integral(p,q):
    return sum((a/(i+1) for i,a in enumerate(mul(p,q))),F(0))

def derivative(p):
    return [i*p[i] for i in range(1,len(p))]

def measure(doc):
    if not isinstance(doc,dict) or set(doc)!={'segments'}:
        raise ValueError('expected an object with only segments')
    raw=doc['segments']
    if not isinstance(raw,list) or not 1<=len(raw)<=1000:
        raise ValueError('expected 1-1000 segments')
    seg=[]
    for s in raw:
        if not isinstance(s,list) or len(s)!=4 or any(not isinstance(p,list) or len(p)!=2 for p in s):
            raise ValueError('each segment needs four ordered [x,y] points')
        seg.append([tuple(map(rational,p)) for p in s])
    if any(s[3]!=seg[(i+1)%len(seg)][0] for i,s in enumerate(seg)):
        raise ValueError('adjacent endpoints must agree and close the path')
    area=mx=my=F(0)
    for s in seg:
        x,y=map(poly,zip(*s))
        dx,dy=map(derivative,(x,y))
        area+=(integral(x,dy)-integral(y,dx))/2
        mx+=integral(mul(x,x),dy)/2
        my-=integral(mul(y,y),dx)/2
    if not area:
        raise ValueError('signed area is zero; centroid undefined')
    return {'signed_area':str(area),'orientation':'ccw' if area>0 else 'cw',
            'first_moments_xy':[str(mx),str(my)],'centroid_xy':[str(mx/area),str(my/area)]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path)
    a=p.parse_args()
    try:
        with a.path.open('rb') as f:
            data=f.read(512001)
        if len(data)>512000:
            raise ValueError('input exceeds 512000 bytes')
        result=measure(json.loads(data))
    except (OSError, ValueError, RecursionError, ZeroDivisionError) as e:
        p.exit(2,f'loopcentroid: {e}\n')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':
    main()
