"""Minimax codebook and block layout with one signaled boundary failure."""
from itertools import combinations,product
from collections import Counter
import json,sys
from block_list import _receipts


def solve(n,statuses,loss,flips,boundaries):
    if type(n) is not int or not 2<=n<=5 or type(boundaries) is not int or not 0<=boundaries<n:
        raise ValueError("two to five bits and a valid number of boundaries")
    if any(type(k) is not int for k in (statuses,loss,flips)) or not 2<=statuses<=min(4,2**n) or not 0<=loss<=1 or not 0<=flips<=1:
        raise ValueError("two to four statuses, up to one bit loss and one flip")
    W=[''.join(x) for x in product('01',repeat=n)]
    best=statuses+1
    cache={}
    for cuts in combinations(range(1,n),boundaries):
        masks=[cuts]+[cuts[:i]+cuts[i+1:] for i in range(len(cuts))]
        layouts=[tuple(b-a for a,b in zip((0,*r),(*r,n))) for r in masks]
        for B in layouts:
            if B not in cache:cache[B]={w:_receipts(w,B,loss,flips) for w in W}
        for C in combinations(W,statuses):
            worst=0
            for i,B in enumerate(layouts):
                tab=cache[B]
                hist=Counter(r for w in C for r in tab[w])
                v=max(hist.values())
                if v>worst:worst=v; witness=(i,min(r for r in hist if hist[r]==v))
                if worst>=best:break
            if worst<best:
                best=worst
                i,r=witness
                answer={"installed_boundaries":list(cuts),"surviving_boundaries":list(masks[i]),
                        "minimum_worst_list":best,"codebook":list(C),"worst_receipt":list(r),
                        "compatible_codewords":[w for w in C if r in cache[layouts[i]][w]]}
    return answer


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**x) for k,x in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
