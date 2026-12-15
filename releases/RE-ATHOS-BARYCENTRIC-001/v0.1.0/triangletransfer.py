"""Interpolate a scalar field on a single nondegenerate triangle using exact arithmetic."""
from fractions import Fraction as F
import json, re, sys

def n(x):
    if type(x) is int and abs(x)<10**36:return F(x)
    if isinstance(x,str) and len(x)<=40 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('expected bounded exact rational coordinates')

def pair(p):
    if not isinstance(p,list) or len(p)!=2:raise ValueError('expected coordinate pair')
    return tuple(map(n,p))

def sub(a,b):return a[0]-b[0],a[1]-b[1]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]

def compute(doc):
    if not isinstance(doc,dict) or set(doc)!={'vertices','values','queries'}:
        raise ValueError('expected vertices, values and queries')
    vs,fs,qs=(doc[k] for k in ('vertices','values','queries'))
    if not all(isinstance(r,list) for r in (vs,fs,qs)) or len(vs)!=3 or len(fs)!=3 or len(qs)>2000:
        raise ValueError('expected three vertices and values, and up to 2000 query points')
    a,b,c=map(pair,vs); values=list(map(n,fs))
    v,w=sub(b,a),sub(c,a); d=cross(v,w)
    if not d:raise ValueError('degenerate triangle')
    out=[]
    for query in qs:
        p=pair(query); q=sub(p,a)
        g,h=cross(q,w)/d,cross(v,q)/d
        weights=(1-g-h,g,h)
        status='outside' if min(weights)<0 else 'boundary' if min(weights)==0 else 'inside'
        out.append({'status':status,'weights':list(map(str,weights)),
                    'value':str(sum(x*y for x,y in zip(weights,values))) if status!='outside' else None})
    return {'twice_signed_area':str(d),'queries':out}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: triangletransfer.py case.json')
        with open(sys.argv[1],'rb') as f: data=f.read(262145)
        if len(data)>262144:raise ValueError('input too large')
        print(json.dumps(compute(json.loads(data)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
