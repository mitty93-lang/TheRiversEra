"""Minimum tolerable quote excess for a requested worst-rate confidence."""
from fractions import Fraction as F
from itertools import combinations
from tail_preference_quote_coverage import quote_coverage,fixture

def tolerance_frontier(modes,low,high,confidence):
    modes=tuple(sorted(set(tuple(map(F,m)) for m in modes)))
    low,high,confidence=map(F,(low,high,confidence))
    if not modes or any(len(x)!=2 or any(v<0 for v in x) for x in modes) or not 0<=low<=high or not 0<confidence<=1:
        raise ValueError("nonnegative quotes, ordered nonnegative interval and positive confidence required")
    knots={low,high}
    for (a,b),(c,d) in combinations(modes,2):
        if b!=d:
            r=(c-a)/(b-d)
            if low<=r<=high:knots.add(r)
    candidates=set()
    for r in knots:
        vals=tuple(a+b*r for a,b in modes)
        cheapest=min(vals)
        candidates.update(v-cheapest for v in vals)
    values=sorted(candidates)
    l,r=0,len(values)-1
    while l<r:
        j=(l+r)//2
        if quote_coverage(modes,low,high,values[j])["confidence"]>=confidence:r=j
        else:l=j+1
    result=quote_coverage(modes,low,high,values[l])
    return dict(tolerance=values[l],realized_confidence=result["confidence"],
                distribution=result["distribution"],witness_rates=result["witness_rates"])

if __name__=="__main__":
    import json
    modes=((0,4),(1,1),(4,0))
    print(json.dumps({str(g):tolerance_frontier(modes,0,4,g) for g in (F(1,3),F(1,2),F(2,3),F(1))},default=str,indent=2))
