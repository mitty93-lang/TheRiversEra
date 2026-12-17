"""Optimal bounded template menu for nested outage monitoring."""
from functools import lru_cache
import json,sys


def solve(prices,templates):
    if not isinstance(prices,(list,tuple)) or not 1<=len(prices)<=12 or any(type(x) is not int or not 1<=x<=1000000 for x in prices):
        raise ValueError("one to twelve positive integer prices required")
    if type(templates) is not int or not 1<=templates<=len(prices):raise ValueError("invalid menu capacity")
    prices=tuple(prices);n=len(prices);dims=1<<n
    costs=[sum(c for j,c in enumerate(prices) if m>>j&1) for m in range(dims)]
    @lru_cache(None)
    def best(left,k):
        if not k:return (0,()) if not left else None
        if left.bit_count()<k:return None
        anchor=left&-left
        if k==1:return (costs[left],(left,))
        x=left
        answer=None
        while x:
            if x&anchor and (left^x).bit_count()>=k-1:
                v=best(left^x,k-1)
                d=(max(costs[x],v[0]),(x,*v[1]))
                if answer is None or d<answer:answer=d
            x=(x-1)&left
        return answer
    cap,masks=best(dims-1,templates)
    return {"worst_actual_cost":cap,"templates":[{"starts":[j for j in range(n) if m>>j&1],"armed_slots":[j for j in range(n) if m>>j&1],"cost":costs[m]} for m in masks]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
