"""Prefix-coded side tags with a hard status shortlist cap."""
from collections import defaultdict
from fractions import Fraction
from heapq import heapify,heappop,heappush
from functools import lru_cache
import json,sys
from block_list import _receipts


def solve(blocks,codebook,loss,flips,weights,list_cap):
    if not isinstance(blocks,(list,tuple)) or not 2<=len(blocks)<=6 or any(type(x) is not int or x<1 for x in blocks) or sum(blocks)>6:raise ValueError("invalid blocks")
    n=sum(blocks);m=len(blocks)
    if not isinstance(codebook,(list,tuple)) or not 2<=len(codebook)<=8 or any(not isinstance(w,str) or len(w)!=n or set(w)-set('01') for w in codebook) or len(set(codebook))!=len(codebook):raise ValueError("invalid codebook")
    if any(type(x) is not int or x not in (0,1) for x in (loss,flips)):raise ValueError("invalid disturbance")
    if not isinstance(weights,(list,tuple)) or len(weights)!=m or any(type(x) is not int or not 1<=x<=10**9 for x in weights):raise ValueError("positive integer weight per layout state")
    if type(list_cap) is not int or not 1<=list_cap<=len(codebook):raise ValueError("invalid shortlist cap")
    L=[tuple(blocks)]+[tuple(blocks[:i])+(blocks[i]+blocks[i+1],)+tuple(blocks[i+2:]) for i in range(m-1)]
    T=[]
    for B in L:
        d=defaultdict(set)
        for w in codebook:
            for r in _receipts(w,B,loss,flips):d[r].add(w)
        T.append(d)
    def peak(mask):
        g=defaultdict(set)
        for i,d in enumerate(T):
            if mask>>i&1:
                for r,v in d.items():g[r].update(v)
        return max(map(len,g.values()))
    valid={i for i in range(1,1<<m) if peak(i)<=list_cap}
    @lru_cache(None)
    def partitions(mask):
        if not mask:return ((),)
        a=mask&-mask;v=mask;out=[]
        while v:
            if v&a and v in valid:out.extend((v,*q) for q in partitions(mask^v))
            v=(v-1)&mask
        return tuple(out)
    def encode(G):
        heap=[(sum(weights[i] for i in range(m) if b>>i&1),j,{b:''}) for j,b in enumerate(G)]
        heapify(heap); serial=len(heap); cost=0
        while len(heap)>1:
            a,_,x=heappop(heap);b,_,y=heappop(heap);cost+=a+b
            z={k:'0'+v for k,v in x.items()};z.update({k:'1'+v for k,v in y.items()})
            heappush(heap,(a+b,serial,z));serial+=1
        return cost,heap[0][2]
    P=partitions((1<<m)-1)
    if not P:return {'feasible':False,'list_cap':list_cap}
    cost,k,G=min((encode(g)[0],len(g),g) for g in P)
    _,prefix=encode(G)
    r=Fraction(cost,sum(weights))
    full=Fraction(encode(tuple(1<<i for i in range(m)))[0],sum(weights))
    return {'feasible':True,'list_cap':list_cap,'expected_bits':[r.numerator,r.denominator],'full_reporting_bits':[full.numerator,full.denominator],
            'tags':[{'states':[i for i in range(m) if b>>i&1],'prefix':prefix[b],'worst_list':peak(b)} for b in G]}


if __name__=='__main__':
    with open(sys.argv[1]) as f:print(json.dumps({k:solve(**v) for k,v in json.load(f).items()},sort_keys=True))
