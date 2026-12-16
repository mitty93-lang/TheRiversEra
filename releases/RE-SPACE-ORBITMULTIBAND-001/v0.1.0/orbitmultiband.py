"""Sharp continuum second moments for multiple bands with stipulated masses."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import q

def solve(s):
    bands=[tuple(map(q,x)) for x in s["bands"]]; m=q(s["mean"])
    if not 1<=len(bands)<=8 or not 0<=m<=1 or any(not 0<=a<=b<=1 or w<0 for a,b,w in bands):
        raise ValueError("invalid band data")
    bands.sort()
    if any(a2<=b1 for (a1,b1,w1),(a2,b2,w2) in zip(bands,bands[1:])) or sum(w for a,b,w in bands)!=1:
        raise ValueError("bands must be disjoint with unit total mass")
    bands=[(a,b,w) for a,b,w in bands if w]
    floor=sum(a*w for a,b,w in bands); ceiling=sum(b*w for a,b,w in bands)
    if not floor<=m<=ceiling:return {"status":"mean_infeasible","mean_interval":[str(floor),str(ceiling)]}
    def clamp(x,a,b):return min(max(x,a),b)
    def mean(x):return sum(w*clamp(x,a,b) for a,b,w in bands)
    ticks=sorted({x for a,b,w in bands for x in (a,b)})
    level=ticks[0]
    if m!=floor:
        for a,b in zip(ticks,ticks[1:]):
            f,g=mean(a),mean(b)
            if f<=m<=g:
                level=a+(b-a)*(m-f)/(g-f) if f!=g else a
                break
    low={clamp(level,a,b):w for a,b,w in bands}
    remaining=m-floor; high={}
    for a,b,w in sorted(bands,key=lambda s:s[0]+s[1],reverse=True):
        give=min(remaining,w*(b-a)); remaining-=give
        r=give/(b-a) if b>a else F(0)
        high[a]=w-r
        if b>a:high[b]=r
    def v(law):return sum(x*x*z for x,z in law.items())
    def pack(law):return [[str(x),str(w)] for x,w in sorted(law.items()) if w]
    l,r=v(low),v(high)
    if remaining or l>r:raise ArithmeticError("inconsistent construction")
    out={"status":"attained_envelope","second_moment_interval":[str(l),str(r)],
         "minimum_law":pack(low),"maximum_law":pack(high)}
    if "target_second_moment" in s:
        z=q(s["target_second_moment"])
        if not l<=z<=r:return dict(out,target_status="outside_envelope")
        t=(z-l)/(r-l) if l!=r else F(0)
        law={x:(1-t)*low.get(x,0)+t*high.get(x,0) for x in set(low)|set(high)}
        out.update(target_status="attained",target_law=pack(law))
    return out
def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitmultiband: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
