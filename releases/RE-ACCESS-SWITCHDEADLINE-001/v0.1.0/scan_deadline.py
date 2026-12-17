"""Exact deadline-first cyclic assisted scanning under a declared joint law."""
import json,sys
from fractions import Fraction as F
def solve(dwell,weights,deadline):
    n=len(dwell)
    if not 1<=n<=9 or any(type(x) is not int or not 1<=x<=32 for x in dwell):raise ValueError("bad dwell")
    T=sum(dwell)
    if type(deadline) is not int or not 0<=deadline<T or len(weights)!=n or any(len(r)!=T for r in weights) or any(type(x)is not int or not 0<=x<=10**5 for r in weights for x in r):raise ValueError("bad deadline or counts")
    N=sum(map(sum,weights))
    if not N:raise ValueError("no cases")
    cost=[]
    for row in weights:
        states=[]
        for end in range(T):
            v=[((end-t)%T,k) for t,k in enumerate(row)]
            states.append((sum(k for u,k in v if u>deadline),sum(u*k for u,k in v)))
        cost.append(states)
    def best(primary):
        dp={0:(0,0,())}
        for m in range(1,1<<n):
            end=sum(x for i,x in enumerate(dwell) if m>>i&1)%T
            options=[]
            for i in range(n):
                if m>>i&1:
                    miss,delay,order=dp[m^(1<<i)]
                    r,s=cost[i][end]
                    options.append((miss+r,delay+s,order+(i,)))
            dp[m]=min(options,key=lambda k:(k[primary],k[1-primary],k[2]))
        x,y,o=dp[(1<<n)-1]
        return dict(order=o,miss_fraction=str(F(x,N)),mean_delay=str(F(y,N)))
    return dict(deadline_first=best(0),mean_first=best(1))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"dwell","weights","deadline"}:raise ValueError("invalid fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:raise SystemExit(str(e))
