"""Exact worst-case review-list width for binary status channels."""
from itertools import combinations
from collections import Counter
import json,sys


def solve(n,statuses,erasures,flips):
    if any(type(x) is not int for x in (n,statuses,erasures,flips)) or not 1<=n<=5 or not 2<=statuses<=min(4,2**n) or not 0<=erasures<=n or not 0<=flips<=n:
        raise ValueError("use 1 to 5 bits, 2 to 4 statuses and valid fault budgets")
    loc=tuple(range(n))
    configs=[]
    for e in range(erasures+1):
        for removed in combinations(loc,e):
            mask=sum(1<<t for t in removed)
            keep=tuple(t for t in loc if t not in removed)
            subsets=[sum(1<<t for t in f) for j in range(min(flips,len(keep))+1) for f in combinations(keep,j)]
            configs.append((mask,subsets))
    receipts=[{(m,(word^f)&~m) for m,ff in configs for f in ff} for word in range(2**n)]
    best=(statuses+1,())
    # A common XOR only renames receipts, so a minimizer may include zero.
    for tail in combinations(range(1,2**n),statuses-1):
        code=(0,*tail)
        count=Counter(r for v in code for r in receipts[v])
        peak=max(count.values())
        if peak<best[0]:best=(peak,code)
    peak,code=best
    count=Counter(r for v in code for r in receipts[v])
    m,v=min(r for r in count if count[r]==peak)
    def word(x):return format(x,f"0{n}b")
    exemplar=''.join("*" if (m>>j)&1 else str((v>>j)&1) for j in reversed(loc))
    return {"minimum_worst_list":peak,"code":[word(x) for x in code],"worst_receipt":exemplar,
            "compatible_codewords":[word(x) for x in code if (m,v) in receipts[x]]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
