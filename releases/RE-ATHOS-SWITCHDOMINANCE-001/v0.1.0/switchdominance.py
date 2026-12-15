"""Exact worst-prior loss for randomized thresholds on fixed synthetic score histograms."""
from fractions import Fraction as F
import json,sys,itertools

def solve(c):
    if not isinstance(c,dict) or set(c)!={'scores','prior','cost'}:raise ValueError('expected scores, prior, cost')
    rows=c['scores']
    if not isinstance(rows,list) or not 1<=len(rows)<=128:raise ValueError('expected 1–128 increasing score rows')
    def rat(x):
        if type(x) not in (int,str) or len(str(x))>24:raise ValueError('expected bounded rational')
        return F(x)
    lo,hi=map(rat,c['prior']);fa,fn=map(rat,c['cost'])
    if not 0<=lo<=hi<=1 or min(fa,fn)<0:raise ValueError('invalid prior or costs')
    prev=None
    for row in rows:
        if not isinstance(row,list) or len(row)!=3 or any(type(x)!=int or abs(x)>1000000 for x in row):raise ValueError('expected integer score, noise count, intent count')
        s,a,b=row
        if min(a,b)<0 or (prev is not None and s<=prev):raise ValueError('invalid scores or counts')
        prev=s
    n=sum(a for _,a,_ in rows); m=sum(b for _,_,b in rows)
    if not n or not m:raise ValueError('both classes required')
    points=[];a=n;b=0
    for s,x,y in [*rows,(None,0,0)]:
        points.append((s,*[(1-p)*fa*F(a,n)+p*fn*F(b,m) for p in (lo,hi)]))
        a-=x;b+=y
    best=min((max(x,y),i,i,F(0)) for i,(_,x,y) in enumerate(points))
    for i,j in itertools.combinations(range(len(points)),2):
        _,a,b=points[i];_,x,y=points[j]
        if (a-b)*(x-y)<0:
            w=(a-b)/(a-b-x+y)
            best=min(best,((1-w)*a+w*x,i,j,w))
    l,i,j,w=best
    return dict(worst_loss=str(l),threshold_a=points[i][0],threshold_b=points[j][0],probability_b=str(w),deterministic_worst_loss=str(min(max(a,b) for _,a,b in points)))

if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('supply one JSON input')
        with open(sys.argv[1],'rb') as f:raw=f.read(32769)
        if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(raw)),indent=2))
    except (ValueError,OSError,TypeError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
