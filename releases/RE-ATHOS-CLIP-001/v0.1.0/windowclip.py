"""Clip finite 2-D segments to a rectangular viewport with exact rationals."""
from fractions import Fraction as F
import json,re,sys

def n(x):
    if type(x) is int and abs(x)<10**38: return F(x)
    if isinstance(x,str) and len(x)<=40 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('coordinates must be bounded exact integers or quoted rationals')

def clip(box,a,b):
    low,high=F(0),F(1)
    for i in (0,1):
        v=b[i]-a[i]
        if not v:
            if not box[i]<=a[i]<=box[i+2]:return None
            continue
        u,w=sorted(((box[i]-a[i])/v,(box[i+2]-a[i])/v))
        low,high=max(low,u),min(high,w)
    if high<low:return None
    return [tuple(a[i]+t*(b[i]-a[i]) for i in (0,1)) for t in (low,high)]

def audit(doc):
    if not isinstance(doc,dict) or set(doc)!={'bounds','segments'}:raise ValueError('expected bounds and segments')
    b,s=doc['bounds'],doc['segments']
    if not isinstance(b,list) or len(b)!=4 or not isinstance(s,list) or len(s)>4000:
        raise ValueError('expected four bounds and up to 4000 segments')
    box=list(map(n,b))
    if box[0]>=box[2] or box[1]>=box[3]:raise ValueError('window must have positive width and height')
    out=[]
    for seg in s:
        if not isinstance(seg,list) or len(seg)!=2 or any(not isinstance(p,list) or len(p)!=2 for p in seg):
            raise ValueError('each segment needs two coordinate pairs')
        a,b=[tuple(map(n,p)) for p in seg]
        result=clip(box,a,b)
        out.append({'status':'outside' if result is None else 'point' if result[0]==result[1] else 'segment',
        'coordinates':None if result is None else [list(map(str,p)) for p in result]})
    return {'results':out}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: windowclip.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(500001)
        if len(r)>500000:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
