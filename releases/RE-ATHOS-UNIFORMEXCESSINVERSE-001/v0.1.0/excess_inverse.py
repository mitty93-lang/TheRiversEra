"""Certified rational brackets for a threshold satisfying an expected excess cap."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_excess import solve as forward
def solve(supports,cap,steps):
    pairs=[(F(a),F(b)) for a,b in supports];c=F(cap)
    if type(steps) is not int or not 1<=steps<=72 or c<0:raise ValueError("bounded nonnegative cap and iteration count required")
    if not 1<=len(pairs)<=7 or any(a>=b for a,b in pairs):raise ValueError("one to seven positive-width supports required")
    l=sum(a for a,b in pairs);h=sum(b for a,b in pairs)
    def risk(t):return F(forward(pairs,t)["expected_excess"])
    rl=risk(l);rh=F(0)
    if c>=rl:h=l;rh=rl
    elif not c:l=h;rl=rh
    else:
        for _ in range(steps):
            t=(l+h)/2;r=risk(t)
            if r==c:l=h=t;rl=rh=r;break
            if r>c:l=t;rl=r
            else:h=t;rh=r
    return dict(lower=str(l),upper=str(h),risk_lower=str(rl),risk_upper=str(rh),exact=l==h,width=str(h-l))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"supports","cap","steps"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
