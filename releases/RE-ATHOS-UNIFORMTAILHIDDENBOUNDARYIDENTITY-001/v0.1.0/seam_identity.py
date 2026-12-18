"""Status-list size with reported or hidden failed boundary identity."""
from collections import Counter
from itertools import product,combinations
import json,sys
from block_list import _receipts


def solve(blocks,statuses,loss,flips):
    if not isinstance(blocks,(list,tuple)) or not 2<=len(blocks)<=5 or any(type(x) is not int or x<1 for x in blocks) or sum(blocks)>5:
        raise ValueError("two or more positive blocks totaling up to five bits")
    n=sum(blocks)
    if type(statuses) is not int or not 2<=statuses<=min(4,2**n) or any(type(x) is not int or not 0<=x<=1 for x in (loss,flips)):
        raise ValueError("invalid status count or disturbance")
    B=[tuple(blocks)]+[tuple(blocks[:i])+(blocks[i]+blocks[i+1],)+tuple(blocks[i+2:]) for i in range(len(blocks)-1)]
    W=[''.join(x) for x in product('01',repeat=n)]
    labelled={w:{(i,r) for i,b in enumerate(B) for r in _receipts(w,b,loss,flips)} for w in W}
    hidden={w:{r for i,r in labelled[w]} for w in W}
    values={}
    for key,table in (('reported',labelled),('hidden',hidden)):
        best=statuses+1
        for C in combinations(W,statuses):
            hist=Counter(r for w in C for r in table[w]); v=max(hist.values())
            if v<best:
                best=v; book=C; receipt=min(r for r in hist if hist[r]==v)
        values[key]={"optimal_worst_list":best,"codebook":book,"worst_receipt":receipt,"matches":[w for w in book if receipt in table[w]]}
    for C in combinations(W,statuses):
        a=Counter(r for w in C for r in labelled[w]); b=Counter(r for w in C for r in hidden[w])
        if max(b.values())>max(a.values()):
            q=min(z for z,x in b.items() if x==max(b.values()))
            values["strict_fixed_codebook_witness"]={"codebook":C,"reported_peak":max(a.values()),"hidden_peak":b[q],"receipt":q,
                "compatible_states_by_word":{w:[i for i in range(len(B)) if (i,q) in labelled[w]] for w in C if q in hidden[w]}}
            break
    return values


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
