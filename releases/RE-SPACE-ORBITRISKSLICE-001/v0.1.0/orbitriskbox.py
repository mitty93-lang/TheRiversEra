"""Exact declared bivariate first-shortfall risk on bounded rational boxes."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import controls,integer,q

@lru_cache(maxsize=512)
def basis(a,b):
    return tuple(controls(tuple(F(i==j) for i in range(4)),a,b) for j in range(4))

def solve(case):
    n=integer(case["states"],1,12)
    source=integer(case["start"],0,n-1)
    cap=integer(case["capacity_j"],0,64)
    steps=integer(case["steps"],0,3)
    depth=integer(case["depth"],0,5)
    pbox,qbox=[tuple(map(q,z)) for z in case["box"]]
    tol=q(case["risk_limit"])
    if not 0<=tol<=1 or not all(0<=a<=b<=1 for a,b in (pbox,qbox)):
        raise ValueError("invalid rational box or risk limit")
    rows=case["outcomes"]
    if not isinstance(rows,list) or not 1<=len(rows)<=80:raise ValueError("provide 1-80 outcomes")
    graph=[[] for _ in range(n)]
    for a,b,draw,c,p,r in rows:
        a=integer(a,0,n-1);b=integer(b,0,n-1);draw=integer(draw,-64,64)
        weights=tuple(map(q,(c,p,r))); c,p,r=weights
        if not all(0<=c+p*x+r*y<=1 for x,y in product(pbox,qbox)):
            raise ValueError("invalid affine probability on the box")
        graph[a].append((b,draw,weights))
    if any(tuple(map(sum,zip(*(w for _,_,w in row))))!=(1,0,0) for row in graph):
        raise ValueError("affine rows must normalize identically")
    live={(source,cap):{(0,0):F(1)}}
    for _ in range(steps):
        next_=defaultdict(lambda:defaultdict(F))
        for (a,e),terms in live.items():
            for b,d,weights in graph[a]:
                if d>e:continue
                dest=next_[b,min(cap,e-d)]
                for (i,j),v in terms.items():
                    for (di,dj),w in zip(((0,0),(1,0),(0,1)),weights):
                        dest[i+di,j+dj]+=v*w
        live=next_
    poly=defaultdict(F,{(0,0):F(1)})
    for row in live.values():
        for key,value in row.items():poly[key]-=value
    terms=sorted((i,j,c) for (i,j),c in poly.items() if c)
    cells=[];areas={s:F(0) for s in ("within_limit","above_limit","unresolved")}
    def split(a,b):
        m=(a+b)/2
        return ((a,m),(m,b)) if a<b else ((a,b),)
    def visit(a,b,c,d,left):
        ptab,qtab=basis(a,b),basis(c,d)
        vals=[sum((w*ptab[i][k]*qtab[j][l] for i,j,w in terms),F(0))
              for k,l in product(range(4),repeat=2)]
        lb,ub=max(F(0),min(vals)),min(F(1),max(vals))
        if ub<=tol: status="within_limit"
        elif lb>tol:status="above_limit"
        elif left and (a<b or c<d):
            for (pa,pb),(qa,qb) in product(split(a,b),split(c,d)):visit(pa,pb,qa,qb,left-1)
            return
        else:status="unresolved"
        areas[status]+=(b-a)*(d-c)
        cells.append({"box":[list(map(str,(a,b))),list(map(str,(c,d)))],"status":status,
                      "risk_enclosure":list(map(str,(lb,ub)))})
    visit(*pbox,*qbox,depth)
    if sum(areas.values())!=(pbox[1]-pbox[0])*(qbox[1]-qbox[0]):raise ArithmeticError("coverage")
    safe=areas["within_limit"]
    return {"power_terms":[[i,j,str(c)] for i,j,c in terms],"partition":cells,"risk_limit":str(tol),
            "safe_area_enclosure":list(map(str,(safe,safe+areas["unresolved"]))),
            "unresolved_area":str(areas["unresolved"])}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f: raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitriskbox: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
