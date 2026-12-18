"""State-specific tag price ceilings with a true inverse-receipt shortlist bound."""
from collections import defaultdict
from functools import cache
from fractions import Fraction

def solve(words, erased, weights, prices, ceilings, cap):
    words,erased,w,p,c=map(tuple,(words,erased,weights,prices,ceilings))
    if not words or not erased or len(w)!=len(erased) or len(c)!=len(w) or len(p)!=2:
        raise ValueError("nonempty words and aligned states, weights, and ceilings required")
    if any(not isinstance(v,str) or len(v)!=len(words[0]) for v in words) or len(set(words))!=len(words):
        raise ValueError("distinct equal-length words required")
    if any(type(i) is not int or not 0<=i<len(words[0]) for i in erased) or len(set(erased))!=len(erased):
        raise ValueError("distinct valid erasure positions required")
    if any(type(x) is not int or x<=0 for x in w+p+(cap,)) or any(type(x) is not int or x<0 for x in c):
        raise ValueError("positive weights/prices/cap and nonnegative ceilings required")
    by_state=[]
    for i in erased:
        inv=defaultdict(set)
        for word in words:inv[word[:i]+word[i+1:]].add(word)
        by_state.append(inv)
    @cache
    def indices(mask):return tuple(i for i in range(len(w)) if mask>>i&1)
    @cache
    def can_stop(mask):
        unions=defaultdict(set)
        for i in indices(mask):
            for r,known in by_state[i].items():
                unions[r].update(known)
                if len(unions[r])>cap:return False
        return True
    @cache
    def best(mask,spent):
        states=indices(mask)
        if any(spent>c[i] for i in states):return None
        if can_stop(mask):
            return spent*sum(w[i] for i in states),tuple((i,"") for i in states)
        answers=[]
        left=(mask-1)&mask
        while left:
            right=mask^left
            A,B=best(left,spent+p[0]),best(right,spent+p[1])
            if A is not None and B is not None:
                tags=tuple(sorted([(i,"0"+t) for i,t in A[1]]+[(i,"1"+t) for i,t in B[1]]))
                answers.append((A[0]+B[0],tags))
            left=(left-1)&mask
        return min(answers,default=None)
    ans=best((1<<len(w))-1,0)
    return None if ans is None else (Fraction(ans[0],sum(w)),tuple(t for _,t in ans[1]))
