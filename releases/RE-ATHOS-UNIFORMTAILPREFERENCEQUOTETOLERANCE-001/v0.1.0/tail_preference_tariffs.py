"""Price a reserve-plan portfolio before asking preferences."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from tail_weight_switch import support_lines

def priced_portfolio(menu,bounds,questions,credit,prices,prep_limit,epsilon=0,depth=2,groups=()):
    if not menu or set(prices)!=set(menu) or any(type(x)!=int or x<1 for x in prices.values()) or type(prep_limit)!=int or prep_limit<min(prices.values()):
        raise ValueError("each plan needs a positive integer price and at least one affordable plan")
    question_costs={F(t):tuple(asks) for t,asks in questions.items()};thresholds=tuple(sorted(question_costs));epsilon=F(epsilon)
    if type(credit)!=int or credit<0 or any(len(v)!=2 or any(type(c)!=int or c<1 for c in v) for v in question_costs.values()):
        raise ValueError("use nonnegative credits and two positive integer costs per question")
    bounds=tuple((F(a),F(b)) for a,b in bounds)
    groups=tuple((tuple(ix),F(a),F(b)) for ix,a,b in groups)
    if not menu or not bounds or not 0<=epsilon<=1 or any(not 0<t<1 for t in thresholds) or type(depth)!=int or depth<0:
        raise ValueError("nonempty menu, interior thresholds and valid depth/ambiguity required")
    if any(len(v)!=len(bounds) or any(x<0 for x in v) for v in menu.values()) or any(not 0<=a<=b<=1 for a,b in bounds) or any(not 0<=a<=b<=1 or len(ix)!=len(set(ix)) or any(i<0 or i>=len(bounds) for i in ix) for ix,a,b in groups):
        raise ValueError("invalid losses or probability constraints")
    envelopes={n:support_lines(tuple(map(F,v)),F(1,2),F(1,5),bounds,groups) for n,v in sorted(menu.items())}
    lines=set().union(*map(set,envelopes.values()))
    cuts={F(0),F(1)}
    for (a,b),(c,d) in combinations(lines,2):
        if b!=d:
            q=(c-a)/(b-d)
            if 0<q<1:cuts.add(q)

    @lru_cache(None)
    def point(q):
        vals={k:max(a+b*q for a,b in ls) for k,ls in envelopes.items()}
        low=min(vals.values())
        return {k:v-low for k,v in vals.items()}

    @lru_cache(None)
    def solve(ready,lo,hi,left,balance):
        probes=[point(q) for q in cuts|{lo,hi} if lo<=q<=hi]
        value,name=min((max(p[n] for p in probes),n) for n in ready)
        best=(value,("choose",name))
        if left:
            for t in thresholds:
                below=min(hi,t+epsilon);above=max(lo,t-epsilon)
                if below<lo or above>hi:continue
                if below==hi and above==lo:continue
                cost_lo,cost_hi=question_costs[t]
                if max(cost_lo,cost_hi)>balance:continue
                a,x=solve(ready,lo,below,left-1,balance-cost_lo)
                b,y=solve(ready,above,hi,left-1,balance-cost_hi)
                v=max(a,b)
                if v<best[0]:best=(v,("ask",t,x,y))
        return best
    return tuple(min((v,sum(prices[n] for n in ready),ready,tree)
                     for size in range(1,len(menu)+1) for ready in combinations(envelopes,size)
                     if sum(prices[n] for n in ready)<=prep_limit
                     for v,tree in (solve(ready,F(0),F(1),depth,b),))
                 for b in range(credit+1))

def fixture(e=0):
    menu={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
    law=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
    q={F(3,8):(3,1),F(1,2):(2,2),F(7,12):(2,2)}
    prices={"steady":2,"middle":5,"spiky":1}
    return {k:priced_portfolio(menu,law,q,3,prices,k,epsilon=e) for k in range(1,9)}

if __name__=="__main__":
    import json
    print(json.dumps({str(e):fixture(e) for e in (F(0),F(1,40))},indent=2,default=str))
