"""Exact setup/question exchange-rate sensitivity for a bounded regret target."""
from fractions import Fraction as F
from itertools import combinations
from tail_preference_tariffs import priced_portfolio

def cost_modes(menu,bounds,questions,prices,target,qcap,epsilon=0,depth=2,groups=()):
    """Return nondominated (setup units, question units) meeting target regret."""
    target=F(target)
    if type(qcap)!=int or qcap<0 or target<0 or not menu or set(prices)!=set(menu) or any(type(x)!=int or x<1 for x in prices.values()):
        raise ValueError("valid tariffs, nonnegative ceiling and query credit cap required")
    ready_limits={sum(prices[k] for k in s) for n in range(1,len(menu)+1) for s in combinations(menu,n)}
    costs=set()
    for limit in ready_limits:
        vals=priced_portfolio(menu,bounds,questions,qcap,prices,limit,epsilon,depth,groups)
        facilities=( (prep,q) for q,(v,prep,_,_) in enumerate(vals) if v<=target )
        costs.update(facilities)
    return tuple(sorted((p,q) for p,q in costs if not any((a,b)!=(p,q) and a<=p and b<=q for a,b in costs)))

def quote(modes,rate):
    rate=F(rate)
    if rate<0:raise ValueError("exchange rate must be nonnegative")
    if not modes:return None,()
    cost=min(p+rate*q for p,q in modes)
    return cost,tuple((p,q) for p,q in modes if p+rate*q==cost)

def switches(modes):
    edges={F(p-a,b-q) for (p,q),(a,b) in combinations(modes,2) if b!=q}
    return tuple(sorted(x for x in edges if x>0 and len(quote(modes,x)[1])>1))

def fixture(target=1,epsilon=0):
    return cost_modes({"steady":(8,8),"middle":(3,9),"spiky":(0,10)},
                      ((F(7,10),F(7,10)),(F(3,10),F(3,10))),
                      {F(3,8):(3,1),F(1,2):(2,2),F(7,12):(2,2)},
                      {"steady":1,"middle":5,"spiky":1},target,5,epsilon)

if __name__=="__main__":
    import json
    print(json.dumps({str(e):{str(g):(fixture(g,e),switches(fixture(g,e))) for g in (F(1),F(1,5),F(0))} for e in (F(0),F(1,40))},default=str,indent=2))
