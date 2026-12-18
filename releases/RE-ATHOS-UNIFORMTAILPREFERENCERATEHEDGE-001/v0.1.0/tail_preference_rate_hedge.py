"""Minimize worst expected quote regret when the setup/question exchange rate is unknown."""
from fractions import Fraction as F
from itertools import combinations
from tail_preference_exchange import fixture,quote

def robust_quotes(modes,low,high):
    modes=tuple(sorted(set(tuple(map(F,x)) for x in modes)))
    low,high=F(low),F(high)
    if not modes or any(len(x)!=2 or any(v<0 for v in x) for x in modes) or not 0<=low<=high:
        raise ValueError("nonempty nonnegative cost modes and ordered nonnegative rates required")
    minima=tuple(quote(modes,r)[0] for r in (low,high))
    gaps={x:tuple(x[0]+r*x[1]-v for r,v in zip((low,high),minima)) for x in modes}
    pure=min((max(v),x) for x,v in gaps.items())
    best=(pure[0],((pure[1],F(1)),))
    for a,b in combinations(modes,2):
        l0,l1=gaps[a];r0,r1=gaps[b]
        denom=l0-l1-r0+r1
        if not denom:continue
        share=(r1-r0)/denom
        if 0<share<1:
            value=max(share*x+(1-share)*y for x,y in zip(gaps[a],gaps[b]))
            best=min(best,(value,((a,share),(b,1-share))))
    return dict(pure_regret=pure[0],pure_mode=pure[1],mixed_regret=best[0],distribution=best[1])

if __name__=="__main__":
    import json
    print(json.dumps({str(b):robust_quotes(fixture(),*b) for b in ((1,2),(0,2),(1,1),(0,4))},default=str,indent=2))
