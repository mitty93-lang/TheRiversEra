from functools import cache
from itertools import permutations
def compare(cost,tests,budget):
    """Adaptive next-test order versus one preselected order, allowing stop but not skips."""
    encoded=tuple((p,tuple(frozenset(g) for g in obs)) for p,obs in tests)
    N=len(cost)
    if not cost or not cost[0] or any(len(row)!=len(cost[0]) for row in cost) or type(budget)!=int or budget<0:raise ValueError("invalid menu or budget")
    if any(type(p)!=int or p<0 or not obs or any(not g for g in obs) or set().union(*obs)!=set(range(N)) for p,obs in encoded):raise ValueError("invalid test menu")
    @cache
    def best(S,left,B,fixed):
        out=[]
        for col in zip(*cost):
            v=[col[i] for i in S]
            if all(x is not None for x in v):out.append(max(v))
        for k in (left[:1] if fixed else left):
            p,obs=encoded[k]
            if p>B:continue
            children=[tuple(i for i in S if i in g) for g in obs]
            child=[best(g,tuple(x for x in left if x!=k),B-p,fixed) for g in children if g]
            if all(x is not None for x in child):out.append(p+max(child))
        return min(out,default=None)
    S=tuple(range(N));L=tuple(range(len(tests)))
    a=best(S,L,budget,False)
    f=[(x,o) for o in permutations(L) if (x:=best(S,o,budget,True)) is not None]
    return a,min(f,default=None)
