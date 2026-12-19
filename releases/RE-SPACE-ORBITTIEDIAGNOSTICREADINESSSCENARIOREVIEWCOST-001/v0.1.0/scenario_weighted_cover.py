def least_review_cost(blockers,prices):
    rows=tuple(frozenset(x) for x in blockers)
    prices=dict(prices)
    if any(not s or not s<=set(prices) for s in rows) or any(type(x)!=int or x<0 for x in prices) or any(type(c)!=int or c<=0 for c in prices.values()):
        raise ValueError("known nonempty blocker sets and positive integer review prices required")
    uniq=set(rows)
    family=tuple(sorted((s for s in uniq if not any(t<s for t in uniq)),key=lambda s:(len(s),tuple(sorted(s)))))
    everyone=set().union(*family)
    best=(sum(prices[i] for i in everyone),len(everyone),tuple(sorted(everyone)))
    def visit(picked,cost,remaining):
        nonlocal best
        if not remaining:
            best=min(best,(cost,len(picked),tuple(sorted(picked))))
            return
        forced={next(iter(s)) for s in remaining if len(s)==1}
        if forced:
            visit(picked|forced,cost+sum(prices[i] for i in forced),tuple(s for s in remaining if s.isdisjoint(forced)))
            return
        pack=set()
        lower=cost
        for s in remaining:
            if s.isdisjoint(pack):
                lower+=min(prices[i] for i in s);pack.update(s)
        if lower>best[0]:return
        for i in sorted(remaining[0],key=lambda j:(prices[j],j)):
            visit(picked|{i},cost+prices[i],tuple(s for s in remaining if i not in s))
    visit(set(),0,family)
    return best[0],best[2]
