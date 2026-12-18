"""Time-weighted expiry of deferred diagnostics on a fixed observation calendar."""
from functools import lru_cache
from itertools import permutations
from diagnostic_order import ALL, CLASSES, MASKS

def gap_calendar(slot,short=1,long=4):
    if not 0<=slot<len(MASKS) or type(short)!=int or type(long)!=int or min(short,long)<1:
        raise ValueError("valid position and positive integer gaps required")
    out=[0]
    for k in range(len(MASKS)):out.append(out[-1]+(long if k==slot else short))
    return tuple(out)

def calendar_policy(order,times,ttl,cap=3,recalls=2):
    if sorted(order)!=list(range(len(MASKS))) or len(times)!=len(order)+1 or any(type(x)!=int for x in times) or times[0]!=0 or any(a>=b for a,b in zip(times,times[1:])) or any(type(x)!=int or x<0 for x in (ttl,cap,recalls)):
        raise ValueError("one strictly increasing observation time per cursor and nonnegative budgets required")
    recent=tuple(sum(1<<j for j in range(i) if t-times[j]<=ttl) for i,t in enumerate(times))
    @lru_cache(None)
    def solve(w,p,bank,k,r):
        for y,c in enumerate(CLASSES):
            if not w & ~c:return ("plan",y)
        if k==0:return None
        def measure(j,p1,b1,r1,kind):
            yes=w & MASKS[order[j]];no=w ^ yes
            if yes and no:
                a=solve(no,p1,b1 & recent[p1],k-1,r1)
                if a is not None:
                    b=solve(yes,p1,b1 & recent[p1],k-1,r1)
                    if b is not None:return (kind,j,a,b)
        if p<len(order):
            a=measure(p,p+1,bank,r,"ask")
            if a:return a
            a=solve(w,p+1,(bank|(1<<p)) & recent[p+1],k,r)
            if a:return ("defer",p,a)
        if r:
            for j in range(p):
                if bank>>j&1:
                    a=measure(j,p,bank^(1<<j),r-1,"recall")
                    if a:return a
        return None
    return solve(ALL,0,0,cap,recalls)

def counts():
    orders=tuple(permutations(range(len(MASKS))))
    return tuple(sum(calendar_policy(p,gap_calendar(j),4) is not None for p in orders) for j in range(len(MASKS)))

if __name__=="__main__":
    print(counts())
