"""Sharp inclusive bounded parameter tail from the first two raw moments."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import q

def solve(s):
    m,v,t=(q(s[k]) for k in ("mean","second_moment","threshold"))
    if not 0<t<1 or not 0<=m<=1 or not m*m<=v<=m:
        raise ValueError("need an interior threshold and feasible unit-interval moments")
    if m>=t and v<=(1+t)*m-t:
        regime="entirely_above"; coeff=(F(1),F(0),F(0))
        if m==1: weights=[(F(1),F(1))]
        else:
            b=(m-v)/(1-m)
            z=(m-b)/(1-b)
            weights=[(b,1-z),(F(1),z)]
    elif m<t and v<=m*t:
        regime="square_majorant"; a=(m*t-v)/(t-m)
        w=(m-a)/(t-a)
        coeff=tuple(c/(t-a)**2 for c in (a*a,-2*a,F(1)))
        weights=[(a,1-w),(t,w)]
    else:
        regime="bounded_three_point"; coeff=(F(0),(1+t)/t,-1/t)
        mid=(m-v)/(t*(1-t)); end=(v-t*m)/(1-t)
        weights=[(F(0),1-mid-end),(t,mid),(F(1),end)]
    law=[(x,w) for x,w in weights if w]
    cert=coeff[0]+coeff[1]*m+coeff[2]*v
    actual=sum(w for x,w in law if x>=t)
    if min(w for _,w in law)<0 or sum(w for _,w in law)!=1 or sum(x*w for x,w in law)!=m or sum(x*x*w for x,w in law)!=v or cert!=actual:
        raise ArithmeticError("inconsistent witness")
    return {"threshold":str(t),"sharp_maximum":str(actual),"regime":regime,
            "majorant_coefficients":list(map(str,coeff)),"attaining_law":[[str(x),str(w)] for x,w in law]}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        cases=json.loads(raw)
        if not isinstance(cases,dict) or not 1<=len(cases)<=16:raise ValueError("expected 1-16 named cases")
        print(json.dumps({k:solve(v) for k,v in cases.items()},indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbittailmoment: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
