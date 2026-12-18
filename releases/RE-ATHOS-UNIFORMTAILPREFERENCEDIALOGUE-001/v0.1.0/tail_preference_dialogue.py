"""Finite-depth robust preference clarification with overlapping answer intervals."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from tail_weight_switch import support_lines

def dialogue(menu,bounds,thresholds,epsilon=0,depth=2,groups=()):
    thresholds=tuple(sorted(set(map(F,thresholds))));epsilon=F(epsilon)
    bounds=tuple((F(a),F(b)) for a,b in bounds)
    groups=tuple((tuple(ix),F(a),F(b)) for ix,a,b in groups)
    if not menu or not bounds or not 0<=epsilon<=1 or any(not 0<t<1 for t in thresholds) or type(depth)!=int or depth<0:
        raise ValueError("nonempty menu, interior thresholds and valid depth/ambiguity required")
    if any(len(v)!=len(bounds) or any(x<0 for x in v) for v in menu.values()) or any(not 0<=a<=b<=1 for a,b in bounds) or any(not 0<=a<=b<=1 or len(ix)!=len(set(ix)) or any(i<0 or i>=len(bounds) for i in ix) for ix,a,b in groups):
        raise ValueError("invalid losses or probability constraints")
    envelopes={n:support_lines(tuple(map(F,v)),F(1,2),F(1,5),bounds,groups) for n,v in sorted(menu.items())}
    lines=set().union(*map(set,envelopes.values()))
    cuts={F(0),F(1)}
    for (a,b),(c,d) in combinations(lines,2):
        if b!=d:
            q=(c-a)/(b-d)
            if 0<q<1:cuts.add(q)

    @lru_cache(None)
    def point(q):
        vals={k:max(a+b*q for a,b in ls) for k,ls in envelopes.items()}
        low=min(vals.values())
        return {k:v-low for k,v in vals.items()}

    @lru_cache(None)
    def solve(lo,hi,left):
        probes=[point(q) for q in cuts|{lo,hi} if lo<=q<=hi]
        value,name=min((max(p[n] for p in probes),n) for n in envelopes)
        best=(value,("choose",name))
        if left:
            for t in thresholds:
                below=min(hi,t+epsilon);above=max(lo,t-epsilon)
                if below<lo or above>hi:continue
                if below==hi and above==lo:continue
                a,x=solve(lo,below,left-1)
                b,y=solve(above,hi,left-1)
                v=max(a,b)
                if v<best[0]:best=(v,("ask",t,x,y))
        return best
    return tuple(solve(F(0),F(1),d) for d in range(depth+1))

def fixture(e=0):
    menu={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
    accepted=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
    return dialogue(menu,accepted,(F(3,8),F(1,2),F(7,12)),e)

if __name__=="__main__":
    import json
    print(json.dumps({str(e):fixture(e) for e in (F(0),F(1,40),F(1,10))},indent=2,default=str))
