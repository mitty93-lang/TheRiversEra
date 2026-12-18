from fractions import Fraction
from shared_permits import frontier as adaptive_frontier
def compare(campaigns,prices):
    if not campaigns or not campaigns[0][0] or not campaigns[0][1]:
        raise ValueError("nonempty calendars, schedules, and horizons required")
    k,n=len(campaigns[0][0]),len(campaigns[0][1])
    if any(len(c)!=k or len(g)!=n for c,g in campaigns):
        raise ValueError("common schedule and time axes required")
    def edge(t,i,j):
        used=0
        for _,g in campaigns:
            p=g[t].get((i,j))
            if p is None:return None
            used|=p
        return used
    points={}
    for a in range(k):
        states={(a,0,tuple(c[a] for c,_ in campaigns))}
        for t in range(n-1):
            nxt=set()
            for i,mask,v in states:
                for j in range(k):
                    e=edge(t,i,j)
                    if e is not None:nxt.add((j,mask|e,tuple(x+c[j] for x,(c,_) in zip(v,campaigns))))
            states=nxt
        for i,mask,v in states:
            e=edge(n-1,i,a)
            if e is None:continue
            mask|=e
            if mask>>len(prices):raise ValueError("unknown permit")
            fee=sum(x for j,x in enumerate(prices) if mask>>j&1)
            val=Fraction(max(v),n)
            points[fee]=min(points.get(fee,val),val)
    far=[]
    for fee,v in sorted(points.items()):
        if not far or v<far[-1][1]:far.append((fee,v))
    return tuple(far),adaptive_frontier(campaigns,prices)
