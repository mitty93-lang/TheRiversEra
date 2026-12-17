"""Exact tradeoff between block boundary count and worst status shortlist."""
from itertools import combinations
import json,sys
import block_list


def solve(n,statuses,loss,flips):
    if type(n) is not int or not 1<=n<=5:raise ValueError("one to five sent bits")
    out=[]
    for b in range(n):
        cost=None; opts=[]
        for cuts in combinations(range(1,n),b):
            edge=(0,*cuts,n)
            widths=[y-x for x,y in zip(edge,edge[1:])]
            r=block_list.solve(widths,statuses,loss,flips)
            v=r["minimum_worst_list"]
            if cost is None or v<cost:cost=v;opts=[]
            if v==cost:opts.append({"block_widths":widths,**r})
        out.append({"boundaries":b,"minimum_worst_list":cost,"optimal_layouts":opts})
    return {"sent_bits":n,"outcomes":out,"strict_improvements":[q for j,q in enumerate(out) if j==0 or q["minimum_worst_list"]<out[j-1]["minimum_worst_list"]]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
