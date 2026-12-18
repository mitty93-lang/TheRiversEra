"""Prefix coding with unequal symbol costs under a hard shortlist cap."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
import json,sys
from block_list import _receipts


def solve(blocks,codebook,loss,flips,weights,list_cap,symbol_costs):
    if not isinstance(blocks,(tuple,list)) or not 2<=len(blocks)<=6 or any(type(x)is not int or x<1 for x in blocks) or sum(blocks)>6:raise ValueError("invalid blocks")
    m=len(blocks);n=sum(blocks)
    if not isinstance(codebook,(tuple,list)) or not 2<=len(codebook)<=8 or any(not isinstance(w,str) or len(w)!=n or set(w)-set('01') for w in codebook) or len(set(codebook))!=len(codebook):raise ValueError("invalid codebook")
    if any(type(x)is not int or x not in (0,1) for x in (loss,flips)):raise ValueError("invalid disturbance")
    if type(list_cap)is not int or not 1<=list_cap<=len(codebook):raise ValueError("invalid list cap")
    if not isinstance(weights,(tuple,list)) or len(weights)!=m or any(type(x)is not int or not 1<=x<=10**9 for x in weights):raise ValueError("invalid weights")
    if not isinstance(symbol_costs,(tuple,list)) or len(symbol_costs)!=2 or any(type(x)is not int or not 1<=x<=10**9 for x in symbol_costs):raise ValueError("invalid symbol costs")
    S=[tuple(blocks)]+[tuple(blocks[:i])+(blocks[i]+blocks[i+1],)+tuple(blocks[i+2:]) for i in range(m-1)]
    T=[]
    for B in S:
        D=defaultdict(set)
        for w in codebook:
            for r in _receipts(w,B,loss,flips):D[r].add(w)
        T.append(D)
    @lru_cache(None)
    def weight(mask):return sum(w for i,w in enumerate(weights) if mask>>i&1)
    @lru_cache(None)
    def peak(mask):
        d=defaultdict(set)
        for i,v in enumerate(T):
            if mask>>i&1:
                for r,W in v.items():d[r].update(W)
        p=max(map(len,d.values()))
        return p,min(q for q,W in d.items() if len(W)==p)
    @lru_cache(None)
    def best(mask,full):
        if peak(mask)[0]<=list_cap and (not full or mask.bit_count()==1):
            return 0,((mask,''),)
        bestval=None
        lo=(mask-1)&mask
        while lo:
            hi=mask^lo;L=best(lo,full);R=best(hi,full)
            if L is not None and R is not None:
                total=L[0]+R[0]+symbol_costs[0]*weight(lo)+symbol_costs[1]*weight(hi)
                tags=tuple((a,'0'+b) for a,b in L[1])+tuple((a,'1'+b) for a,b in R[1])
                val=(total,tags)
                if bestval is None or val<bestval:bestval=val
            lo=(lo-1)&mask
        return bestval
    whole=(1<<m)-1;r=best(whole,False)
    if r is None:return {'feasible':False}
    def rat(v):
        q=Fraction(v,weight(whole));return [q.numerator,q.denominator]
    return {'feasible':True,'expected_symbol_cost':rat(r[0]),'full_reporting_cost':rat(best(whole,True)[0]),
            'tags':[{'prefix':p,'states':[i for i in range(m) if mask>>i&1],'max_list':peak(mask)[0],
                     'worst_receipt':peak(mask)[1]} for mask,p in r[1]]}


if __name__=='__main__':
    with open(sys.argv[1]) as f:print(json.dumps({k:solve(**v) for k,v in json.load(f).items()},sort_keys=True))
