"""Exact minimax two-profile mixtures of deterministic switch scan orders."""
from fractions import Fraction as F
from itertools import permutations,combinations
import json,sys

def solve(d):
    if set(d)!={"dwell","counts"}:raise ValueError("expected dwell and counts")
    a,c=d["dwell"],d["counts"];n=len(a)
    if not 1<=n<=6 or len(c)!=2 or any(len(r)!=n for r in c):raise ValueError("bad dimensions")
    if any(type(x) is not int or not 1<=x<=5000 for x in a) or any(type(x) is not int or not 0<=x<=10000 for r in c for x in r) or any(not sum(r) for r in c):raise ValueError("bad timing or counts")
    p,q=[[F(x,sum(r)) for x in r] for r in c]
    xy={}
    for o in permutations(range(n)):
        t=0;x=y=F(0)
        for i in o:t+=a[i];x+=p[i]*t;y+=q[i]*t
        xy.setdefault((x,y),o)
    best_y=None;k=[]
    for x,y in sorted(xy):
        if best_y is None or y<best_y:k.append((x,y));best_y=y
    worst,bx,by,o,v,h=min((max(x,y),x,y,xy[x,y],xy[x,y],F(1)) for x,y in k)
    fixed=worst
    for (x,y),(u,w) in combinations(k,2):
        e,f=x-y,u-w
        if e*f>=0:continue
        z=-f/(e-f);value=z*x+(1-z)*u
        pick=(value,value,value,xy[x,y],xy[u,w],z)
        if pick<(worst,bx,by,o,v,h):worst,bx,by,o,v,h=pick
    return dict(worst_fixed=str(fixed),worst_mixed=str(worst),profile_means=[str(bx),str(by)],
                mixture=[dict(order=o,probability=str(h)),dict(order=v,probability=str(1-h))] if h<1 else [dict(order=o,probability="1")])
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:r=json.loads(f.read(16385))
        print(json.dumps(solve(r),indent=2))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
