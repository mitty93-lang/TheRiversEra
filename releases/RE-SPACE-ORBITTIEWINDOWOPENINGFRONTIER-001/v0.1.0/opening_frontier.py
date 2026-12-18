from fractions import Fraction
def frontier(cost,windows):
    """Exact nondominated window-opening cost and peak-world campaign average."""
    if not windows or not cost or any(len(c)!=2 for c in cost):
        raise ValueError("nonempty two-world costs and windows required")
    n=len(windows); points={}
    for first,(a,b) in enumerate(cost):
        states={(first,a,b,0):(first,)}
        for gates in windows[:-1]:
            nxt={}
            for (i,a,b,f),p in states.items():
                for j,(x,y) in enumerate(cost):
                    fee=gates.get((i,j))
                    if fee is not None:
                        nxt.setdefault((j,a+x,b+y,f+fee),p+(j,))
            states=nxt
        for (i,a,b,f),p in states.items():
            fee=windows[-1].get((i,first))
            if fee is not None:
                k=(f+fee,Fraction(max(a,b),n))
                points.setdefault(k,p)
    prev=None; out=[]
    for (f,v),p in sorted(points.items()):
        if prev is None or v<prev:out.append((f,v,p));prev=v
    return tuple(out)
