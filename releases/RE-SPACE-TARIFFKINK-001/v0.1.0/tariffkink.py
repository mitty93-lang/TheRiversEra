"""Exact one-phase price sensitivity for an ideal discrete cyclic storage model."""
import json, sys
from fractions import Fraction as F

def frontier(phases,c,focus):
    if type(c) is not int or not 0<=c<=12 or type(phases) is not list or not 1<=len(phases)<=16 or type(focus) is not int or not 0<=focus<len(phases):
        raise ValueError("bounded capacity, phases and tariff index required")
    if any(type(r) is not list or len(r)!=4 or any(type(v) is not int or not 0<=v<=40 for v in r) for r in phases):
        raise ValueError("each phase requires demand, generation, purchase cap and fixed tariff")
    lines={}
    for start in range(c+1):
        dp={(start,0):(0,())}
        for i,(d,g,l,p) in enumerate(phases):
            nxt={}
            for (s,q),(a,path) in dp.items():
                for t in range(c+1):
                    received=d+t-s
                    b=max(0,received-g)
                    if received<0 or b>l:continue
                    z=(t,b if i==focus else q)
                    v=(a+(b*p if i!=focus else 0),path+((s,t,b),))
                    if z not in nxt or v<nxt[z]:nxt[z]=v
            dp=nxt
        for (end,b),v in dp.items():
            if end==start and (b not in lines or v<lines[b]):lines[b]=v
    active=[]
    for b,(a,path) in sorted(lines.items()):
        lo=F(0); hi=None; ok=True
        for k,(j,_) in lines.items():
            if b==k:continue
            x=F(j-a,b-k)
            if b>k:hi=x if hi is None else min(hi,x)
            else:lo=max(lo,x)
        if hi is not None and hi<lo:ok=False
        if ok:active.append(dict(purchased_at_variable_price=b,fixed_cost=a,from_price=str(lo),
                                 through_price=None if hi is None else str(hi),witness=path))
    return active

if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:
            r=json.loads(f.read(16385))
        print(json.dumps(frontier(r["phases"],r["capacity"],r["focus"]),indent=2))
    except (ValueError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
