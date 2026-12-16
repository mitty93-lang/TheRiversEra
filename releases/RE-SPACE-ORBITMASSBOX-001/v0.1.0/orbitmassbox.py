"""Exact finite-support moment feasibility with atomwise mass intervals."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import q

def solve(s):
    rows=sorted(tuple(map(q,row)) for row in s["atoms"]); m=q(s["mean"])
    if not 1<=len(rows)<=10 or len({r[0] for r in rows})!=len(rows) or any(not (0<=x<=1 and 0<=a<=b<=1) for x,a,b in rows) or not 0<=m<=1:
        raise ValueError("invalid atoms or mean")
    n=len(rows)
    if sum(r[1] for r in rows)>1 or sum(r[2] for r in rows)<1:
        return {"status":"mass_infeasible"}
    def mean_extreme(reverse):
        w=[a for x,a,b in rows]; left=1-sum(w)
        for i in range(n-1,-1,-1) if reverse else range(n):
            _,a,b=rows[i]
            h=min(left,b-a);w[i]+=h;left-=h
        return sum(r[0]*v for r,v in zip(rows,w))
    lowmean,highmean=mean_extreme(False),mean_extreme(True)
    if not lowmean<=m<=highmean:return {"status":"mean_infeasible","mean_interval":list(map(str,(lowmean,highmean)))}
    values=[]
    def add(ws):
        if all(a<=w<=b for (x,a,b),w in zip(rows,ws)):
            values.append((sum(x*x*w for (x,a,b),w in zip(rows,ws)),tuple(ws)))
    if n==1:add([F(1)])
    for i,j in combinations(range(n),2):
        rest=[k for k in range(n) if k not in (i,j)]
        x,y=rows[i][0],rows[j][0]
        for ws in product(*(set(rows[k][1:]) for k in rest)):
            R=1-sum(ws); M=m-sum(rows[k][0]*w for k,w in zip(rest,ws))
            v=(M-x*R)/(y-x);u=R-v
            full=[F(0)]*n;full[i]=u;full[j]=v
            for k,w in zip(rest,ws):full[k]=w
            add(full)
    lo,lw=min(values);hi,hw=max(values)
    def render(ws):return [[str(x),str(w)] for (x,a,b),w in zip(rows,ws)]
    out={"status":"attained","mean_interval":list(map(str,(lowmean,highmean))),
         "second_moment_interval":list(map(str,(lo,hi))),"minimum_law":render(lw),"maximum_law":render(hw)}
    if "target_second_moment" in s:
        t=q(s["target_second_moment"])
        if not lo<=t<=hi:return dict(out,target_status="outside_envelope")
        alpha=(t-lo)/(hi-lo) if hi!=lo else F(0)
        out.update(target_status="attained",target_law=render([(1-alpha)*x+alpha*y for x,y in zip(lw,hw)]))
    return out

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitmassbox: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
