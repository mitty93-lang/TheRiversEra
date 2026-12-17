"""Optimal worst-case list width with marked versus unmarked loss."""
from itertools import combinations,product
from collections import Counter
import json,sys


def possible(word,loss,flips,marked):
    n=len(word);out=set()
    for k in range(loss+1):
        for erased in combinations(range(n),k):
            alive=tuple(i for i in range(n) if i not in erased)
            for j in range(min(flips,len(alive))+1):
                for f in combinations(alive,j):
                    out.add(''.join('*' if i in erased else str(int(word[i])^(i in f)) for i in range(n) if marked or i not in erased))
    return out


def solve(n,statuses,loss,flips,marked):
    if any(type(x) is not int for x in (n,statuses,loss,flips)) or not 1<=n<=5 or not 2<=statuses<=min(4,2**n) or not 0<=loss<=min(2,n) or not 0<=flips<=min(2,n) or type(marked) is not bool:
        raise ValueError("use up to five bits, four statuses, two losses and two flips")
    words=[''.join(v) for v in product('01',repeat=n)]
    table={w:possible(w,loss,flips,marked) for w in words}
    best=statuses+1;witness=None;receipt=None
    for C in combinations(words,statuses):
        h=Counter(r for w in C for r in table[w])
        peak=max(h.values())
        if peak<best:best,witness,receipt=peak,C,min(r for r in h if h[r]==peak)
    return {"minimum_worst_list":best,"codebook":list(witness),"worst_receipt":receipt,"compatible":[w for w in witness if receipt in table[w]]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
