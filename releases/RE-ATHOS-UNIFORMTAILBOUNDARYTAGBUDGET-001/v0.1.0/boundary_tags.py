"""Exact compressed side tags for the identity of a failed separator."""
from functools import lru_cache
from itertools import product
import json,sys
from block_list import _receipts


def solve(blocks,codebook,loss,flips):
    if not isinstance(blocks,(list,tuple)) or not 2<=len(blocks)<=6 or any(type(x) is not int or x<1 for x in blocks) or sum(blocks)>6:
        raise ValueError("two to six blocks within six bits")
    n=sum(blocks);m=len(blocks)
    if not isinstance(codebook,(list,tuple)) or not 2<=len(codebook)<=8 or any(not isinstance(w,str) or len(w)!=n or set(w)-set('01') for w in codebook) or len(set(codebook))!=len(codebook):
        raise ValueError("2–8 distinct binary words of the installed width")
    if any(type(x) is not int or not 0<=x<=1 for x in (loss,flips)):raise ValueError("one loss and one flip maximum")
    layouts=[tuple(blocks)]+[tuple(blocks[:i])+(blocks[i]+blocks[i+1],)+tuple(blocks[i+2:]) for i in range(m-1)]
    state=[]
    for B in layouts:
        tab={}
        for j,w in enumerate(codebook):
            for r in _receipts(w,B,loss,flips):tab[r]=tab.get(r,0)|(1<<j)
        state.append(tab)
    @lru_cache(None)
    def group(mask):
        allr={}
        for i,T in enumerate(state):
            if mask>>i&1:
                for r,z in T.items():allr[r]=allr.get(r,0)|z
        peak=max(x.bit_count() for x in allr.values())
        rec=min(r for r,x in allr.items() if x.bit_count()==peak)
        return peak,rec,allr[rec]
    @lru_cache(None)
    def opt(left,k):
        if k==1:return group(left)[0],(left,)
        a=left&-left;best=None;v=left
        while v:
            if v&a and (left^v).bit_count()>=k-1:
                score,g=opt(left^v,k-1)
                q=(max(score,group(v)[0]),(v,*g))
                if best is None or q<best:best=q
            v=(v-1)&left
        return best
    out=[]
    for k in range(1,m+1):
        v,G=opt((1<<m)-1,k)
        row=[]
        for g in G:
            cost,r,mask=group(g)
            row.append({'states':[i for i in range(m) if g>>i&1],'worst_list':cost,'receipt':r,'compatible':[w for j,w in enumerate(codebook) if mask>>j&1]})
        out.append({'tags':k,'optimal_worst_list':v,'tag_groups':row})
    return out


if __name__=='__main__':
    with open(sys.argv[1]) as f:print(json.dumps({k:solve(**x) for k,x in json.load(f).items()},sort_keys=True))
