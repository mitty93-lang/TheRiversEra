"""Exact pooled deadline grace versus expected price for failure tags."""
from collections import defaultdict
from fractions import Fraction
from functools import cache

def frontier(words, erased, weights, prices, deadlines, cap):
    words,positions,w,p,c=map(tuple,(words,erased,weights,prices,deadlines))
    if not words or not positions or len(w)!=len(positions) or len(c)!=len(w) or len(p)!=2:
        raise ValueError("nonempty words and aligned state vectors required")
    if any(not isinstance(x,str) for x in words) or len(set(words))!=len(words) or len({len(x) for x in words})!=1:
        raise ValueError("distinct equal-length words required")
    if any(type(i) is not int or not 0<=i<len(words[0]) for i in positions) or len(set(positions))!=len(positions):
        raise ValueError("distinct valid erasure positions required")
    if any(type(x) is not int or x<=0 for x in w+p+(cap,)) or any(type(x) is not int or x<0 for x in c):
        raise ValueError("positive weights/prices/cap and nonnegative deadlines required")
    inv=[]
    for i in positions:
        a=defaultdict(set)
        for word in words:a[word[:i]+word[i+1:]].add(word)
        inv.append(a)

    @cache
    def indices(mask):return tuple(i for i in range(len(w)) if mask>>i&1)
    @cache
    def stop(mask):
        groups=defaultdict(set)
        for i in indices(mask):
            for receipt, candidates in inv[i].items():
                g=groups[receipt];g.update(candidates)
                if len(g)>cap:return False
        return True

    @cache
    def best(mask,spent):
        ix=indices(mask)
        if stop(mask):
            return ((sum(max(0,spent-c[i]) for i in ix),spent*sum(w[i] for i in ix),tuple((i,"") for i in ix)),)
        candidates={}
        left=(mask-1)&mask
        while left:
            for a,b,X in best(left,spent+p[0]):
                for u,v,Y in best(mask^left,spent+p[1]):
                    key=a+u,b+v
                    ts=tuple(sorted([(i,"0"+t) for i,t in X]+[(i,"1"+t) for i,t in Y]))
                    if key not in candidates or ts<candidates[key]:candidates[key]=ts
            left=(left-1)&mask
        previous=None
        out=[]
        for (g,e),ts in sorted(candidates.items()):
            if previous is None or e<previous:previous=e;out.append((g,e,ts))
        return tuple(out)
    return tuple((g,Fraction(e,sum(w)),tuple(t for _,t in ts))
                 for g,e,ts in best((1<<len(w))-1,0))
