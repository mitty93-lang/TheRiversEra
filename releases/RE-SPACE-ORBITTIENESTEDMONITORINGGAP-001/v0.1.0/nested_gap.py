"""Exact weighted adaptivity gap for a nested outage family."""
import json,sys


def solve(prices):
    if not isinstance(prices,(list,tuple)) or not 1<=len(prices)<=64 or any(type(x) is not int or not 1<=x<=10**9 for x in prices):
        raise ValueError("enter 1 to 64 positive integer reading prices")
    m=len(prices)
    return {"horizon":m+1,"checkpoints":list(range(m+1)),
            "calendars":[[-1,0,-1]]+[[j,m-j,k] for j in range(m) for k in (j,m)],
            "forced_fixed_slots":list(range(m)),"fixed_worst_cost":sum(prices),
            "adaptive_worst_cost":max(prices),"adaptive_policy":"read only at the first observed down slot"}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:v=json.load(f)
        print(json.dumps({k:solve(x) for k,x in v.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
