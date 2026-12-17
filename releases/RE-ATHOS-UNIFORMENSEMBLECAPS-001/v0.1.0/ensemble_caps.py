"""Exact all-profile probability and mean-excess cap threshold certificates."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_excess import solve as forward
def solve(profiles,probability_cap,excess_cap,steps):
    A,B=F(probability_cap),F(excess_cap)
    if not 1<=len(profiles)<=12 or type(steps)is not int or not 1<=steps<=64 or not 0<=A<=1 or B<0:raise ValueError("invalid profile, cap or iteration count")
    models=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in models):raise ValueError("invalid support")
    tops=[sum(b for a,b in s) for s in models]
    lo=min(sum(a for a,b in s) for s in models);hi=max(tops)
    def risk(t):
        v=[forward(s,t) for s in models]
        return [(F(x["probability_above"]),F(x["expected_excess"])) for x in v]
    def okay(R):return all(p<=A and e<=B for p,e in R)
    def receipt(t,R):
        p=max(x[0] for x in R);e=max(x[1] for x in R)
        return dict(threshold=str(t),max_probability=str(p),max_expected_excess=str(e),
          probability_witnesses=[i for i,x in enumerate(R) if x[0]==p],
          expected_excess_witnesses=[i for i,x in enumerate(R) if x[1]==e],
          violations=[dict(profile=i,probability=v[0]>A,expected_excess=v[1]>B)
                      for i,v in enumerate(R) if v[0]>A or v[1]>B])
    l,h=risk(lo),risk(hi)
    if okay(l):hi,h=lo,l
    elif not A or not B:lo,l=hi,h
    else:
        for _ in range(steps):
            t=(lo+hi)/2;r=risk(t)
            if okay(r):
                hi,h=t,r
                if any((0<A<1 and p==A) or (B>0 and e==B) for p,e in r):lo,l=t,r;break
            else:lo,l=t,r
    return dict(lower=receipt(lo,l),upper=receipt(hi,h),exact=lo==hi,width=str(hi-lo))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","probability_cap","excess_cap","steps"}:raise ValueError("invalid fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
