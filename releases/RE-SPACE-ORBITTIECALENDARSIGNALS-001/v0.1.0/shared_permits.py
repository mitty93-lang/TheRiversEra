from fractions import Fraction
def frontier(campaigns,prices):
    """Share once-purchased permits across menus with known operational alternatives."""
    if not campaigns: raise ValueError("at least one campaign required")
    best={0:Fraction(0)}
    for costs,windows in campaigns:
        if not costs or not windows: raise ValueError("nonempty schedule choices and windows required")
        choices={}
        for first,x in enumerate(costs):
            states={(first,0):x}
            for w in windows[:-1]:
                nxt={}
                for (prev,used),value in states.items():
                    for j,y in enumerate(costs):
                        permit=w.get((prev,j))
                        if permit is not None:
                            key=j,used|permit
                            nxt[key]=min(nxt.get(key,value+y),value+y)
                states=nxt
            for (last,used),value in states.items():
                permit=windows[-1].get((last,first))
                if permit is not None:
                    key=used|permit
                    v=Fraction(value,len(windows))
                    choices[key]=min(choices.get(key,v),v)
        nxt={}
        for m,x in best.items():
            for k,y in choices.items():
                union=m|k
                val=max(x,y)
                nxt[union]=min(nxt.get(union,val),val)
        best=nxt
    points={}
    for m,v in best.items():
        fee=sum(x for i,x in enumerate(prices) if m>>i&1)
        if m>>len(prices):raise ValueError("permit mask exceeds price table")
        points[fee]=min(points.get(fee,v),v)
    ans=[]    
    for fee,v in sorted(points.items()):
        if not ans or v<ans[-1][1]:ans.append((fee,v))
    return tuple(ans)
