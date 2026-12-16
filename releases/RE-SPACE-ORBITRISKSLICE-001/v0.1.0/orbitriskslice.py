"""Exact quadratic first-shortfall extrema on correlated parameter polygons."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import integer,q
from orbitriskbox import solve as box_model

def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def extrema(terms,v):
    A,B,C,D,E,G=(terms.get(k,F(0)) for k in ((0,0),(1,0),(0,1),(2,0),(1,1),(0,2)))
    def f(z):
        x,y=z
        return A+B*x+C*y+D*x*x+E*x*y+G*y*y
    edges=list(zip(v,v[1:]+v[:1]))
    points={a:"vertex" for a in v}
    for (x,y),(u,w) in edges:
        dx,dy=u-x,w-y
        b=B*dx+C*dy+2*D*x*dx+E*(x*dy+y*dx)+2*G*y*dy
        c=D*dx*dx+E*dx*dy+G*dy*dy
        if c:
            t=-b/(2*c)
            if 0<t<1:points[x+t*dx,y+t*dy]="edge stationary"
    det=4*D*G-E*E
    if det:
        z=((E*C-2*G*B)/det,(E*B-2*D*C)/det)
        if all(orient(a,b,z)>0 for a,b in edges):points[z]="interior stationary"
    def result(z):
        return {"risk":str(f(z)),"parameter":list(map(str,z)),"kind":points[z]}
    return result(min(points,key=lambda z:(f(z),z))),result(max(points,key=lambda z:(f(z),z))),len(points)

def solve(s):
    n=integer(s["steps"],0,2)
    v=[tuple(map(q,x)) for x in s["polygon"]]
    if not 3<=len(v)<=10 or len(set(v))!=len(v) or any(len(a)!=2 or any(not 0<=x<=1 for x in a) for a in v):
        raise ValueError("expected 3-10 unique corners in the unit square")
    if any(orient(a,b,c)<=0 for a,b in zip(v,v[1:]+v[:1]) for c in v if c not in (a,b)):
        raise ValueError("requires strictly convex counterclockwise polygon")
    # This bounded implementation requires probabilities valid on the surrounding unit square.
    p=box_model(dict(s,steps=n,depth=0,risk_limit=1,box=[[0,1],[0,1]]))["power_terms"]
    expr={(i,j):F(c) for i,j,c in p}
    lo,hi,total=extrema(expr,v)
    _,rect_hi,_=extrema(expr,[(F(0),F(0)),(F(1),F(0)),(F(1),F(1)),(F(0),F(1))])
    return {"power_terms":p,"minimum":lo,"maximum":hi,"candidate_count":total,
            "unit_square_comparator_maximum":rect_hi["risk"]}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply one JSON path")
        with Path(sys.argv[1]).open("rb") as f: raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitriskslice: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
