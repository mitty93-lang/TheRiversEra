"""Least worst-case reading cost with chronological contiguous templates."""
import json,sys


def solve(prices,templates):
    if not isinstance(prices,(list,tuple)) or not 1<=len(prices)<=256 or any(type(x) is not int or not 0<x<=10**9 for x in prices):
        raise ValueError("1 to 256 positive integer prices required")
    if type(templates) is not int or not 1<=templates<=len(prices):raise ValueError("invalid template count")
    def greedy(cap):
        parts=[];part=[];subtotal=0
        for j,p in enumerate(prices):
            if subtotal+p>cap:
                parts.append(part);part=[];subtotal=0
            part.append(j);subtotal+=p
        return parts+[part]
    lo,hi=max(prices),sum(prices)
    while lo<hi:
        mid=(lo+hi)//2
        if len(greedy(mid))<=templates:hi=mid
        else:lo=mid+1
    parts=greedy(lo)
    # Split deterministically if an exact-size menu is wanted, without raising peak.
    while len(parts)<templates:
        i=next(i for i,p in enumerate(parts) if len(p)>1)
        parts[i:i+1]=[parts[i][:1],parts[i][1:]]
    return {"worst_cost":lo,"schedule":[{"eligible_starts":p,"armed_slots":p,"earliest_bill":sum(prices[j] for j in p)} for p in parts]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
