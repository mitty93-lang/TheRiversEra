from functools import cache
from itertools import permutations
def compare(cost,tests,budget):
    """Adaptive, fixed order with skips, and fixed order without skips."""
    N=len(cost)
    T=tuple((fee,tuple(frozenset(x) for x in obs)) for fee,obs in tests)
    if not cost or not cost[0] or any(len(r)!=len(cost[0]) for r in cost) or type(budget)!=int or budget<0:
        raise ValueError("invalid schedules or fee budget")
    if any(type(f)!=int or f<0 or not o or any(not x for x in o) or set().union(*o)!=set(range(N)) for f,o in T):
        raise ValueError("invalid diagnostic")
    @cache
    def best(S,left,B,mode):
        ans=[]
        for col in zip(*cost):
            x=[col[i] for i in S]
            if all(v is not None for v in x):ans.append(max(x))
        if mode==1 and left:
            v=best(S,left[1:],B,mode)
            if v is not None:ans.append(v)
        for k in left if mode==0 else left[:1]:
            fee,obs=T[k]
            if fee>B:continue
            sub=[tuple(i for i in S if i in z) for z in obs]
            children=[best(x,tuple(j for j in left if j!=k),B-fee,mode) for x in sub if x]
            if all(v is not None for v in children):ans.append(fee+max(children))
        return min(ans,default=None)
    S=tuple(range(N));L=tuple(range(len(T)))
    vals=[best(S,L,budget,0)]
    for mode in (1,2):
        outcomes=[v for p in permutations(L) if (v:=best(S,p,budget,mode)) is not None]
        vals.append(min(outcomes,default=None))
    return tuple(vals)
