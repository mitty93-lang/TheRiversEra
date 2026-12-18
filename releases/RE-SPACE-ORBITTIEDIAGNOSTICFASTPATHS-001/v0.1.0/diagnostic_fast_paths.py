"""Allocate two fast diagnostic service paths across alternative timetables."""
from functools import lru_cache
from itertools import permutations,combinations
from diagnostic_order import ALL, CLASSES, MASKS

def clock_gaps(place):
    if type(place)!=int or not 0<=place<6:raise ValueError("invalid long gap location")
    return tuple(4 if i==place else 1 for i in range(6))

def priority_policy(order,gaps,ttl,durations,cap=3,recalls=2):
    if sorted(order)!=list(range(len(MASKS))) or len(gaps)!=len(order) or any(type(x)!=int or x<1 for x in gaps) or len(durations)!=len(order) or any(type(v)!=int or v<0 for v in (ttl,cap,recalls,*durations)):
        raise ValueError("positive integer gaps and nonnegative integer budgets required")
    @lru_cache(None)
    def solve(worlds,cursor,bank,k,r,clock):
        for y,cls in enumerate(CLASSES):
            if not worlds & ~cls:return ("plan",y)
        if not k:return None
        def eligible(choices,when):
            return tuple((i,t) for i,t in choices if when-t<=ttl)
        def ask(j,next_pos,kept,left,end,kind):
            one=worlds & MASKS[order[j]];zero=worlds ^ one
            if zero and one:
                b=eligible(kept,end)
                x=solve(zero,next_pos,b,k-1,left,end)
                if x is not None:
                    y=solve(one,next_pos,b,k-1,left,end)
                    if y is not None:return (kind,j,x,y)
        if cursor<len(order):
            end=clock+gaps[cursor]
            a=ask(cursor,cursor+1,bank,r,end,"ask")
            if a:return a
            a=solve(worlds,cursor+1,eligible(bank+((cursor,clock),),end),k,r,end)
            if a:return ("defer",cursor,a)
        if r:
            for j,t in bank:
                end=clock+durations[order[j]]
                if end-t<=ttl:
                    a=ask(j,cursor,tuple(x for x in bank if x!=(j,t)),r-1,end,"recall")
                    if a:return a
        return None
    return solve(ALL,0,(),cap,recalls,0)

def two_fast(pair):
    if len(pair)!=2 or len(set(pair))!=2 or any(j not in range(6) for j in pair):raise ValueError("two distinct diagnostic IDs required")
    return tuple(0 if j in pair else 2 for j in range(6))

def frontier():
    schedules=tuple(clock_gaps(p) for p in (0,2,5))
    orders=tuple(permutations(range(len(MASKS))))
    result={}
    for pair in combinations(range(6),2):
        counts=[0,0,0];common=0
        ds=two_fast(pair)
        for o in orders:
            survives=tuple(priority_policy(o,g,4,ds) is not None for g in schedules)
            common+=all(survives)
            counts=[x+y for x,y in zip(counts,survives)]
        result[pair]=(tuple(counts),common)
    return result

if __name__=="__main__":
    import json
    print(json.dumps({str(k):v for k,v in frontier().items()},indent=2))
