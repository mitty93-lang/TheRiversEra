"""Classify equivalent coordinates on a periodic skewed two-dimensional integer grid."""
import argparse
import json
from pathlib import Path

def pair(v):
    if not isinstance(v,list) or len(v)!=2 or any(type(k) is not int or abs(k)>10**18 for k in v):
        raise ValueError('expected [x,y] integers with absolute value at most 10^18')
    return v

def bezout(a,b):
    x,y,u,v=1,0,0,1
    g,h=abs(a),abs(b)
    while h:
        q,r=divmod(g,h)
        g,h,x,u,y,v=h,r,u,x-q*u,v,y-q*v
    return g,x if a>=0 else -x,y if b>=0 else -y

def canonical(basis):
    if not isinstance(basis,list) or len(basis)!=2:
        raise ValueError('expected two period vectors')
    (a,c),(b,d)=map(pair,basis)
    det=a*d-b*c
    if not det:
        raise ValueError('period vectors must have nonzero determinant')
    g,u,v=bezout(c,d)
    w=abs(det)//g
    return w,g,(a*u+b*v)%w

def residue(point,w,g,k):
    x,y=pair(point)
    n,r=divmod(y,g)
    return (x-n*k)%w,r

def classify(doc):
    if not isinstance(doc,dict) or set(doc)!={'periods','points'}:
        raise ValueError('expected an object with only periods and points')
    ps=doc['points']
    if not isinstance(ps,list) or len(ps)>4096:
        raise ValueError('expected an array of at most 4096 points')
    w,g,k=canonical(doc['periods'])
    classes={}
    for i,point in enumerate(ps):
        classes.setdefault(residue(point,w,g,k),[]).append(i)
    return {'canonical_periods':[[w,0],[k,g]], 'class_count':w*g,
            'groups':[{'representative':list(r),'point_indexes':classes[r]} for r in sorted(classes)]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('json',type=Path)
    a=p.parse_args()
    try:
        with a.json.open('rb') as f:
            data=f.read(700001)
        if len(data)>700000: raise ValueError('input exceeds 700000 bytes')
        result=classify(json.loads(data))
    except (OSError,ValueError,RecursionError) as e:
        p.exit(2,f'gridoresidue: {e}\n')
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
