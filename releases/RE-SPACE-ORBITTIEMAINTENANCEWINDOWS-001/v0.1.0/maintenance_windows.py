from fractions import Fraction
def solve(cost,fees,windows):
    """Each windows[k] is the permitted directed edge leaving run k."""
    n=len(windows)
    if not n or not cost or len(fees)!=len(cost) or any(len(x)!=len(cost) for x in fees):
        raise ValueError("nonempty schedules and windows, square fees required")
    best=[]
    for first,(a,b) in enumerate(cost):
        d={(first,a,b,0):(first,)}
        for allowed in windows[:-1]:
            out={}
            for (last,a,b,f),p in d.items():
                for j,(u,v) in enumerate(cost):
                    if (last,j) in allowed:
                        out.setdefault((j,a+u,b+v,f+fees[last][j]),p+(j,))
            d=out
        for (last,a,b,f),p in d.items():
            if (last,first) in windows[-1]:
                x=f+fees[last][first]
                best.append((max(a,b)+x,x,p))
    if not best:return None
    v,f,p=min(best)
    return Fraction(v,n),f,p
