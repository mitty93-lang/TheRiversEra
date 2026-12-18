from functools import cache
def optimize(cost,tests,budget):
    """Finite robust diagnostic decision tree with a per-path test-fee cap."""
    if not cost or not cost[0] or any(len(x)!=len(cost[0]) for x in cost) or type(budget)!=int or budget<0:raise ValueError("invalid menu or budget")
    encoded=[]
    N=len(cost)
    for fee,obs in tests:
        obs=tuple(frozenset(r) for r in obs)
        if type(fee)!=int or fee<0 or not obs or any(not r for r in obs) or set(range(N))!=set().union(*obs):
            raise ValueError("each test must have a nonnegative price and cover all calendars")
        encoded.append((fee,obs))
    @cache
    def best(S,available,left):
        options=[]
        for j in range(len(cost[0])):
            v=[cost[i][j] for i in S]
            if all(x is not None for x in v):options.append((max(v),(0,j)))
        for k,(fee,obs) in enumerate(encoded):
            if not available>>k&1 or fee>left:continue
            subs=[tuple(i for i in S if i in group) for group in obs]
            nexts=[best(s,available^(1<<k),left-fee) for s in subs if s]
            if all(x is not None for x in nexts):
                options.append((fee+max(x[0] for x in nexts),(1,k,tuple(x[1] for x in nexts))))
        return min(options,default=None)
    return best(tuple(range(N)),(1<<len(encoded))-1,budget)
