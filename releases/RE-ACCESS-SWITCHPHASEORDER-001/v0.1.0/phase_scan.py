"""Exact weighted scan delay for arrivals at declared points in a cyclic accessible menu."""
from fractions import Fraction as F
import json,sys
def solve(dwell,arrival,request):
    n=len(dwell)
    if not 1<=n<=10 or any(type(v) is not int or not 1<=v<=30 for v in dwell):raise ValueError("invalid dwell")
    total=sum(dwell)
    if len(arrival)!=total or len(request)!=n or any(type(v) is not int or not 0<=v<=10000 for v in arrival+request) or not sum(arrival) or not sum(request):raise ValueError("invalid weights")
    delay=[sum(a*((k-t)%total) for t,a in enumerate(arrival)) for k in range(total)]
    dp={0:(0,())}
    for m in range(1,1<<n):
        end=sum(v for i,v in enumerate(dwell) if m>>i&1)
        dp[m]=min((dp[m^(1<<i)][0]+request[i]*delay[end%total],dp[m^(1<<i)][1]+(i,)) for i in range(n) if m>>i&1)
    def evaluate(order):
        t=0;w=0
        for i in order:t+=dwell[i];w+=request[i]*delay[t%total]
        return str(F(w,sum(request)*sum(arrival)))
    nominal=tuple(sorted(range(n),key=lambda i:(not request[i],F(dwell[i],request[i]) if request[i] else 0,i)))
    order=dp[(1<<n)-1][1]
    return dict(order=order,expected_periods=evaluate(order),restart_order=nominal,restart_order_expected_periods=evaluate(nominal))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:r=json.loads(f.read(8193))
        if set(r)!={"dwell","arrival","request"}:raise ValueError("unknown fields")
        print(json.dumps(solve(**r),sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:raise SystemExit(str(e))
