from fractions import Fraction
from itertools import product
def solve(costs,n,budget):
    """Minimum worst fixed-world average with at most budget cyclic schedule changes."""
    if not costs or n<1 or budget<0: raise ValueError("nonempty costs and valid limits required")
    best=None
    for first,(x,y) in enumerate(costs):
        d={(first,0,x,y):(first,)}
        for _ in range(n-1):
            out={}
            for (last,k,a,b),path in d.items():
                for i,(u,v) in enumerate(costs):
                    t=k+(last!=i)
                    if t<=budget:out.setdefault((i,t,a+u,b+v),path+(i,))
            d=out
        for (last,k,a,b),path in d.items():
            k+=last!=first
            if k<=budget:
                candidate=(max(a,b),k,path)
                best=candidate if best is None else min(best,candidate)
    return Fraction(best[0],n),best[1],best[2]

if __name__=="__main__":
    data=((5,9),(8,6))
    nchecks=0
    for costs in (data,((0,5),(6,0),(3,3)),((7,5),(5,8),(9,1))):
        for n in range(1,6):
            for limit in range(n+1):
                opts=[]
                for path in product(range(len(costs)),repeat=n):
                    switches=sum(a!=b for a,b in zip(path,path[1:]+path[:1]))
                    if switches<=limit:
                        score=max(sum(costs[i][j] for i in path) for j in (0,1))
                        opts.append((Fraction(score,n),switches))
                assert solve(costs,n,limit)[:2]==min(opts)
                nchecks+=1
    print(nchecks,"literal checks; worked",[(k,solve(data,3,k)[:2]) for k in range(4)])
