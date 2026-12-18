"""Minimax regret with a worst-path budget and reply-specific query costs."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from tail_weight_switch import support_lines

def budgeted_dialogue(menu,bounds,questions,credit,epsilon=0,depth=2,groups=()):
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
    def solve(lo,hi,left,balance):
        probes=[point(q) for q in cuts|{lo,hi} if lo<=q<=hi]
        value,name=min((max(p[n] for p in probes),n) for n in envelopes)
        best=(value,("choose",name))
        if left:
            for t in thresholds:
                below=min(hi,t+epsilon);above=max(lo,t-epsilon)
                if below<lo or above>hi:continue
                if below==hi and above==lo:continue
                cost_lo,cost_hi=question_costs[t]
                if max(cost_lo,cost_hi)>balance:continue
                a,x=solve(lo,below,left-1,balance-cost_lo)
                b,y=solve(above,hi,left-1,balance-cost_hi)
                v=max(a,b)
                if v<best[0]:best=(v,("ask",t,x,y))
        return best
    return tuple(solve(F(0),F(1),depth,b) for b in range(credit+1))

def fixture(e=0,flat=False):
    menu={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
    accepted=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
    choices={F(3,8):(3,3) if flat else (3,1),F(1,2):(2,2),F(7,12):(2,2)}
    return budgeted_dialogue(menu,accepted,choices,5,epsilon=e)

if __name__=="__main__":
    import json
    print(json.dumps({f"{e}|flat={flat}":fixture(e,flat) for e in (F(0),F(1,40)) for flat in (False,True)},indent=2,default=str))
