"""Exact circular template schedules with an allowed cut menu."""
from bisect import bisect_right
import json,sys


def solve(prices,cuts,templates):
    if not isinstance(prices,(list,tuple)) or not 1<=len(prices)<=256 or any(type(z) is not int or z<1 or z>10**9 for z in prices):
        raise ValueError("one to 256 positive bounded integer prices")
    n=len(prices)
    if not isinstance(cuts,(list,tuple)) or not cuts or any(type(z) is not int or not 0<=z<n for z in cuts):
        raise ValueError("at least one permitted cut before a phase label")
    C=sorted(set(cuts))
    if type(templates) is not int or not 1<=templates<=len(C):
        raise ValueError("invalid number of templates")
    A=[list(i%n for i in range(a,b)) for a,b in zip(C,C[1:]+[C[0]+n])]
    P=[sum(prices[i] for i in z) for z in A]
    def partition(j,cap):
        Y=P[j:]+P[:j];pref=[0]
        for z in Y:pref.append(pref[-1]+z)
        t=0;out=[]
        while t<len(Y):
            end=bisect_right(pref,pref[t]+cap)-1
            if end==t:return None
            out.append(list((j+i)%len(Y) for i in range(t,end)));t=end
        return out
    lo,hi=max(P),sum(P)
    while lo<hi:
        m=(lo+hi)//2
        if any(len(partition(j,m))<=templates for j in range(len(P))):hi=m
        else:lo=m+1
    G=next(v for j in range(len(P)) if len(v:=partition(j,lo))<=templates)
    while len(G)<templates:
        j=next(i for i,g in enumerate(G) if len(g)>1)
        G[j:j+1]=[G[j][:1],G[j][1:]]
    B=[[i for a in g for i in A[a]] for g in G]
    return {"worst_cost":lo,"permitted_cuts":C,"chosen_cuts":[g[0] for g in B],
            "templates":[{"eligible_starts":g,"armed_slots":g,"actual_worst_bill":sum(prices[i] for i in g)} for g in B]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
