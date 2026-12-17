"""Minimax status shortlists with block-labelled deletions."""
from itertools import combinations,product
from collections import Counter
import json,sys


def _receipts(w,blocks,loss,flips):
    n=len(w);out=set();ends=[];k=0
    for z in blocks:
        ends.append(range(k,k+z));k+=z
    for e in range(loss+1):
        for rm in combinations(range(n),e):
            alive=[i for i in range(n) if i not in rm]
            for f in range(min(flips,len(alive))+1):
                for bad in combinations(alive,f):
                    out.add(tuple(''.join(str(int(w[i])^(i in bad)) for i in B if i not in rm) for B in ends))
    return out


def solve(blocks,statuses,loss,flips):
    if not isinstance(blocks,(list,tuple)) or not blocks or any(type(n) is not int or n<1 for n in blocks) or sum(blocks)>5:
        raise ValueError("provide positive block widths totalling at most five")
    n=sum(blocks)
    if any(type(x) is not int for x in (statuses,loss,flips)) or not 2<=statuses<=min(4,2**n) or not 0<=loss<=min(2,n) or not 0<=flips<=min(2,n):
        raise ValueError("invalid channel or status count")
    W=[''.join(v) for v in product('01',repeat=n)]
    R={w:_receipts(w,blocks,loss,flips) for w in W}
    best=statuses+1
    for C in combinations(W,statuses):
        counts=Counter(r for w in C for r in R[w])
        v=max(counts.values())
        if v<best:
            best=v;book=C;receipt=min(r for r,k in counts.items() if k==v)
    return {"minimum_worst_list":best,"codebook":list(book),"worst_receipt":list(receipt),"compatible":[w for w in book if receipt in R[w]]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
