"""Exact cyclic scan timing given a joint request/arrival phase law."""
import json,sys
from pathlib import Path
from fractions import Fraction as F
def solve(dwell,weights):
    n=len(dwell)
    if not 1<=n<=9 or any(type(d)!=int or not 1<=d<=32 for d in dwell):raise ValueError("invalid dwell")
    T=sum(dwell)
    if len(weights)!=n or any(len(row)!=T for row in weights) or any(type(x)!=int or not 0<=x<=10**5 for row in weights for x in row):raise ValueError("invalid joint counts")
    item=[sum(row) for row in weights];phase=[sum(col) for col in zip(*weights)];N=sum(item)
    if not N:raise ValueError("no observations")
    def costs(table):return [[sum(x*((c-a)%T) for a,x in enumerate(row)) for c in range(T)] for row in table]
    C=costs(weights);D=costs([[p*a for a in phase] for p in item])
    def best(C):
        dp={0:(0,())}
        for m in range(1,1<<n):
            end=sum(t for i,t in enumerate(dwell) if m>>i&1)%T
            dp[m]=min((dp[m^(1<<i)][0]+C[i][end],dp[m^(1<<i)][1]+(i,)) for i in range(n) if m>>i&1)
        return dp[(1<<n)-1]
    exact,order=best(C);_,baseline=best(D)
    t=0;actual=0
    for i in baseline:t=(t+dwell[i])%T;actual+=C[i][t]
    return dict(joint_order=order,joint_expected_delay=str(F(exact,N)),factorized_order=baseline,
                factorized_order_delay_under_joint_law=str(F(actual,N)))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:x=json.loads(f.read(32769))
        if set(x)!={"dwell","weights"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**x),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
