"""Compute an exact ordered planar convex hull from file-supplied points."""
from fractions import Fraction as F
import json,re,sys

def number(x):
    if type(x) is int and abs(x)<10**30:return F(x)
    if isinstance(x,str) and len(x)<=32 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('expected bounded exact integers or quoted rational coordinates')

def turn(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def hull(raw):
    if not isinstance(raw,list) or not 1<=len(raw)<=10000 or any(not isinstance(p,list) or len(p)!=2 for p in raw):
        raise ValueError('expected 1 to 10000 coordinate pairs')
    pts=sorted({tuple(map(number,p)) for p in raw})
    def half(seq):
        stack=[]
        for p in seq:
            while len(stack)>=2 and turn(stack[-2],stack[-1],p)<=0:stack.pop()
            stack.append(p)
        return stack[:-1]
    h=pts if len(pts)<3 else half(pts)+half(reversed(pts))
    area=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(h,h[1:]+h[:1]))/2
    return {'extreme_points':[list(map(str,p)) for p in h],'unique_points':len(pts),
            'area':str(area),'kind':'polygon' if len(h)>=3 else 'line' if len(h)==2 else 'point'}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: hullwitness.py points.json')
        with open(sys.argv[1],'rb') as f:r=f.read(400001)
        if len(r)>400000:raise ValueError('file too large')
        print(json.dumps(hull(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
