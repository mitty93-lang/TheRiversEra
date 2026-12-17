"""Exact joint cap certificate for uniform-sum probability and expected overshoot."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_excess import solve as forward

def solve(supports,probability_cap,excess_cap,steps):
    A=F(probability_cap);B=F(excess_cap)
    G=[(F(a),F(b)) for a,b in supports]
    if not 0<=A<=1 or B<0 or type(steps)is not int or not 1<=steps<=72 or not 1<=len(G)<=7 or any(a>=b for a,b in G):raise ValueError("invalid bounded caps/supports")
    lo=sum(a for a,b in G);hi=sum(b for a,b in G)
    def risk(t):
        q=forward(G,t);return F(q["probability_above"]),F(q["expected_excess"])
    def pack(t,R):
        return dict(threshold=str(t),probability=str(R[0]),expected_excess=str(R[1]),
                    violated=[n for n,r,c in zip(("probability","expected_excess"),R,(A,B)) if r>c])
    l,h=risk(lo),risk(hi)
    if l[0]<=A and l[1]<=B:hi=lo;h=l
    elif not A or not B:lo=hi;l=h
    else:
        for _ in range(steps):
            t=(lo+hi)/2;Q=risk(t)
            if Q[0]<=A and Q[1]<=B:
                hi,h=t,Q
                if Q[0]==A or Q[1]==B:lo,l=t,Q;break
            else:lo,l=t,Q
    return dict(lower=pack(lo,l),upper=pack(hi,h),width=str(hi-lo),exact=lo==hi)
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"supports","probability_cap","excess_cap","steps"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
