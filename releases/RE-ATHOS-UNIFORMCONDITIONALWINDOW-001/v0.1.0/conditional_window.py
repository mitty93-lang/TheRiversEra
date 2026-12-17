"""Certify nonmonotone conditional excess caps for calibrated univariate mixtures."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from moment_blend import weights

def solve(profiles,mean,second_moment,cap,interval,depth):
    if not 1<=len(profiles)<=12 or type(depth) is not int or not 0<=depth<=7:raise ValueError("invalid dimensions")
    g=[tuple(map(F,s)) for s in profiles]
    m,q,c=map(F,(mean,second_moment,cap)); L,H=map(F,interval)
    if L>=H or c<0 or any(a>=b for a,b in g):raise ValueError("invalid intervals or cap")
    C=[(F(1),(a+b)/2,(a*a+a*b+b*b)/3) for a,b in g]
    V=[]
    for n in range(1,min(3,len(g))+1):
        for ids in combinations(range(len(g)),n):
            w=weights([C[i] for i in ids],(F(1),m,q))
            if w and all(x>0 for x in w):
                v=[F(0)]*len(g)
                for i,x in zip(ids,w):v[i]=x
                V.append(tuple(v))
    if not V:return dict(feasible=False)
    knots=sorted({L,H,*[x for s in g for x in s if L<x<H]})
    def bounds(v,a,b):
        # Ratio cap is equivalent to E[(X-t)+] - c P(X>t) <= 0.
        # On a knot-free interval this function is quadratic in t.
        A=B=D=F(0)
        for (l,h),w in zip(g,v):
            if not w or a>=h:continue
            if b<=l:
                B-=w;D+=w*((l+h)/2-c)
            else:
                z=w/(h-l)
                A+=z/2;B+=z*(c-h);D+=z*(h*h/2-c*h)
        out=[A*a*a+B*a+D,A*b*b+B*b+D]
        if A:
            x=-B/(2*A)
            if a<x<b:out.append(A*x*x+B*x+D)
        return min(out),max(out)
    rows=[]
    def split(a,b,d):
        r=[bounds(v,a,b) for v in V]
        if max(h for l,h in r)<=0:kind="safe"
        elif max(l for l,h in r)>0:kind="unsafe"
        elif d:
            m=(a+b)/2;split(a,m,d-1);split(m,b,d-1);return
        else:kind="unresolved"
        rows.append(dict(interval=[str(a),str(b)],status=kind))
    for a,b in zip(knots,knots[1:]):split(a,b,depth)
    return dict(feasible=True,vertices=len(V),intervals=rows,
                certified_safe_width=str(sum((F(x["interval"][1])-F(x["interval"][0]) for x in rows if x["status"]=="safe"),F(0))))

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","cap","interval","depth"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
