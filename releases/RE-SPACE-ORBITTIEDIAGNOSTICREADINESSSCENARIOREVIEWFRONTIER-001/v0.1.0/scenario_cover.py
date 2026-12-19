def minimum_cover(blockers):
    family=tuple(frozenset(x) for x in blockers)
    if any(not s or any(type(i)!=int or i<0 for i in s) for s in family):
        raise ValueError("each blocker requires known nonnegative scenario indices")
    uniq=set(family)
    key=lambda s:(len(s),tuple(sorted(s)))
    initial=tuple(sorted((s for s in uniq if not any(t<s for t in uniq)),key=key))
    incumbent=tuple(sorted(set().union(*initial)))
    def visit(picked,rows):
        nonlocal incumbent
        if not rows:
            chosen=tuple(sorted(picked))
            if (len(chosen),chosen)<(len(incumbent),incumbent):incumbent=chosen
            return
        singles=frozenset(min(s) for s in rows if len(s)==1)
        if singles:
            visit(picked|singles,tuple(s for s in rows if s.isdisjoint(singles)))
            return
        pack=set()
        lower=0
        for s in rows:
            if s.isdisjoint(pack):
                lower+=1;pack.update(s)
        if len(picked)+lower>len(incumbent):return
        for j in sorted(rows[0]):
            visit(picked|{j},tuple(s for s in rows if j not in s))
    visit(frozenset(),initial)
    return incumbent
