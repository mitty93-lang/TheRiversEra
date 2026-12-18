"""Minimax preference regret after asking one binary threshold question."""
from fractions import Fraction as F
from itertools import combinations, product
from tail_weight_regions import compile_map,forms,at

def build(menu,masses,bounds,groups=()):
    bounds=tuple(bounds);groups=tuple(groups);masses=tuple(masses)
    rank,cells=compile_map(menu,masses,bounds,groups)
    masses=tuple(map(F,masses))
    bounds=tuple((F(a),F(b)) for a,b in bounds)
    groups=tuple((tuple(ix),F(a),F(b)) for ix,a,b in groups)
    planes={n:forms(tuple(map(F,v)),masses,bounds,groups) for n,v in sorted(menu.items())}
    points=tuple(sorted({p for poly,_ in cells for p in poly}))
    levels=tuple(sorted({p[1] for p in points}))
    edges=tuple(sorted({tuple(sorted((a,b))) for poly,_ in cells for a,b in zip(poly,poly[1:]+poly[:1]) if a[1]!=b[1]}))
    baseline={name:max(max(at(l,p) for l in lines)-rank(p)[1] for p in points)
              for name,lines in planes.items()}
    values={name:{p:max(at(l,p) for l in lines)-rank(p)[1] for p in points}
            for name,lines in planes.items()}
    def lines_for(name,t,side):
        z=values[name]
        constants=[v for p,v in z.items() if side*(p[1]-t)>=0]
        lines={(max(constants),F(0))} if constants else set()
        for a,b in edges:
            if min(a[1],b[1])<t<max(a[1],b[1]):
                s=(z[b]-z[a])/(b[1]-a[1])
                lines.add((z[a]-s*a[1],s))
        return frozenset(lines)

    def at_cut(t):
        t=F(t)
        if not 0<=t<=1:raise ValueError("threshold outside [0,1]")
        def score(name,side):
            z=values[name]
            v=[r for p,r in z.items() if side*(p[1]-t)>=0]
            for a,b in edges:
                if min(a[1],b[1])<t<max(a[1],b[1]):
                    v.append(z[a]+(z[b]-z[a])*(t-a[1])/(b[1]-a[1]))
            return max(v)
        below=min((score(n,-1),n) for n in planes)
        above=min((score(n,1),n) for n in planes)
        return max(below[0],above[0]),below[1],above[1]

    candidates=set(levels)
    for lo,hi in zip(levels,levels[1:]):
        center=(lo+hi)/2
        low={n:lines_for(n,center,-1) for n in planes}
        high={n:lines_for(n,center,1) for n in planes}
        for a,b in product(planes,repeat=2):
            for (c,d),(e,f) in combinations(low[a]|high[b],2):
                if d!=f:
                    cut=(e-c)/(d-f)
                    if lo<cut<hi:candidates.add(cut)
    score,cut,left,right=min((score,t,a,b) for t in candidates for score,a,b in (at_cut(t),))
    return dict(no_question=min(baseline.values()),cut=cut,left=left,right=right,worst=score),at_cut

def fixture():
    return build({"steady":(5,5,5),"spiky":(1,1,7)},(1,F(1,2),F(1,5)),((0,1),(0,1),(0,F(3,10))))

if __name__=="__main__":
    import json
    print(json.dumps(fixture()[0],indent=2,default=str))
