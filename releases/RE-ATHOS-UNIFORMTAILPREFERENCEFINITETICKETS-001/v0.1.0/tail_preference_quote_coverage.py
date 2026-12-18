"""Exact robust chance coverage for an uncertain question-credit exchange rate."""
from fractions import Fraction as F
from tail_preference_exchange import fixture

def quote_coverage(modes,low,high,tolerance):
    modes=tuple(sorted(set(tuple(map(F,m)) for m in modes)))
    low,high,tolerance=map(F,(low,high,tolerance))
    if not modes or any(len(m)!=2 or any(c<0 for c in m) for m in modes) or not 0<=low<=high or tolerance<0:
        raise ValueError("nonnegative costs, ordered rates and nonnegative tolerance required")
    intervals={}
    for a,b in modes:
        left,right=low,high
        for c,d in modes:
            delta=b-d
            if delta>0:right=min(right,(tolerance-a+c)/delta)
            elif delta<0:left=max(left,(tolerance-a+c)/delta)
            elif a-c>tolerance:
                left,right=F(1),F(0)
                break
        if left<=right:intervals[a,b]=(left,right)
    ends=sorted({low,high}|{x for v in intervals.values() for x in v})
    points=tuple(sorted(set(ends)|{(a+b)/2 for a,b in zip(ends,ends[1:])}))
    indices={m:tuple(i for i,t in enumerate(points) if lo<=t<=hi)
             for m,(lo,hi) in intervals.items()}
    selected=[];witness=[];i=0
    while i<len(points):
        end,m=max((v[-1],m) for m,v in indices.items() if i in v)
        selected.append(m);witness.append(points[i]);i=end+1
    count=len(selected)
    return dict(confidence=F(1,count),distribution=tuple((m,F(1,count)) for m in selected),
                witness_rates=tuple(witness),acceptable_intervals=tuple(sorted(intervals.items())))

if __name__=="__main__":
    import json
    sets={"two_quotes":(fixture(),1,2,0),"three_quotes":(((0,4),(1,1),(4,0)),0,4,F(1,4))}
    print(json.dumps({k:quote_coverage(*v) for k,v in sets.items()},default=str,indent=2))
