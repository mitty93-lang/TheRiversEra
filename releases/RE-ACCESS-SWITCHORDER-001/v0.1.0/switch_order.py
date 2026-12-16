"""Exact fixed-order switch scanning under two stipulated usage profiles."""
from fractions import Fraction as F
import json,sys

def solve(d):
    if set(d)!={"dwell","counts"}:raise ValueError("dwell and counts required")
    a,b=d["dwell"],d["counts"];n=len(a)
    if not 1<=n<=8 or len(b)!=2 or any(len(r)!=n for r in b):raise ValueError("bad dimensions")
    if any(type(t)!=int or not 1<=t<=5000 for t in a) or any(type(k)!=int or not 0<=k<=10000 for r in b for k in r) or any(not sum(r) for r in b):raise ValueError("bad measurements")
    p,q=[[F(k,sum(r)) for k in r] for r in b]
    dp={0:{(F(0),F(0)):()}}
    for mask in range(1,1<<n):
        end=sum(a[i] for i in range(n) if mask & 1<<i); cand={}
        for i in range(n):
            if mask & 1<<i:
                for (cx,cy),o in dp[mask^(1<<i)].items():
                    k=cx+end*p[i],cy+end*q[i]; path=o+(i,)
                    cand[k]=min(cand.get(k,path),path)
        best=None;keep={}
        for x,y in sorted(cand):
            if best is None or y<best:keep[x,y]=cand[x,y];best=y
        dp[mask]=keep
    final=dp[(1<<n)-1];win=min(final,key=lambda k:(max(k),sum(k),final[k]))
    def score(o):
        t=0;x=y=F(0)
        for i in o:t+=a[i];x+=p[i]*t;y+=q[i]*t
        return [str(x),str(y)]
    # Nominal expected completion via ascending dwell/probability.
    nominal=tuple(sorted(range(n),key=lambda i:(not p[i],F(a[i])/p[i] if p[i] else 0,i)))
    return dict(order=final[win],profile_means=list(map(str,win)),worst_mean=str(max(win)),
                nominal_first_order=nominal,nominal_profile_means=score(nominal),frontier_size=len(final))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(16385))
        print(json.dumps(solve(d),indent=2))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:raise SystemExit(str(e))
