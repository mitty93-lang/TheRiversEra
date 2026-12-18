from calendar_commitment import compare
def frontier(campaigns,prices,partition):
    """One schedule per observable calendar class; permits bought before observing the class."""
    groups=tuple(tuple(g) for g in partition)
    if not campaigns or any(not g for g in groups) or sorted(i for g in groups for i in g)!=list(range(len(campaigns))):
        raise ValueError("partition must cover calendars exactly once")
    if any(type(p)!=int or p<0 for p in prices):raise ValueError("nonnegative integer permit prices required")
    choices={}
    for mask in range(1<<len(prices)):
        filtered=[(c,[{e:0 for e,m in w.items() if not(m&~mask)} for w in gates]) for c,gates in campaigns]
        out=[]
        for group in groups:
            f,_=compare([filtered[i] for i in group],())
            if not f:break
            out.append(f[0][1])
        if len(out)==len(groups):
            fee=sum(p for i,p in enumerate(prices) if mask>>i&1)
            value=max(out)
            choices[fee]=min(choices.get(fee,value),value)
    result=[]
    for fee,v in sorted(choices.items()):
        if not result or v<result[-1][1]:result.append((fee,v))
    return tuple(result)
