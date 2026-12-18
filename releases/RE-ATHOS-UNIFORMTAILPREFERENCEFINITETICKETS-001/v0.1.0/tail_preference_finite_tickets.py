"""Exact quote-confidence guarantees with a finite integer ticket pool."""
from fractions import Fraction as F
from tail_preference_quote_coverage import quote_coverage,fixture
from tail_preference_quote_tolerance import tolerance_frontier

def finite_coverage(modes,low,high,tolerance,tickets):
    if type(tickets)!=int or tickets<1:raise ValueError("positive integer tickets required")
    result=quote_coverage(modes,low,high,tolerance)
    selected=tuple(m for m,_ in result["distribution"])
    k=len(selected)
    copies,extra=divmod(tickets,k)
    allocation=tuple((m,copies+int(i<extra)) for i,m in enumerate(selected))
    return dict(confidence=F(copies,tickets),allocation=allocation,
                cover_size=k,witness_rates=result["witness_rates"])

def finite_tolerance(modes,low,high,confidence,tickets):
    confidence=F(confidence)
    if type(tickets)!=int or tickets<1 or not 0<confidence<=1:
        raise ValueError("positive tickets and confidence in (0,1] required")
    need=confidence*tickets
    e=(need.numerator+need.denominator-1)//need.denominator
    cover_lim=tickets//e
    modes=tuple(modes)
    result=tolerance_frontier(modes,low,high,F(1,cover_lim))
    best=finite_coverage(modes,low,high,result["tolerance"],tickets)
    return {"tolerance":result["tolerance"],"required_tickets":e,**best}

if __name__=="__main__":
    import json
    menu=((0,4),(1,1),(4,0))
    print(json.dumps({n:finite_coverage(menu,0,4,0,n) for n in range(1,10)},default=str,indent=2))
