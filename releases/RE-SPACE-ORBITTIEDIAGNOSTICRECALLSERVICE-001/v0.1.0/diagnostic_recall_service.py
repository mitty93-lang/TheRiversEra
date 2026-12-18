"""Exact recall service latency on a fixed orbital diagnostic timetable."""
from functools import lru_cache
from itertools import permutations
from diagnostic_order import ALL, CLASSES, MASKS

def clock_gaps(place):
    if type(place)!=int or not 0<=place<6:raise ValueError("invalid long gap location")
    return tuple(4 if i==place else 1 for i in range(6))

def service_policy(order,gaps,ttl,service,cap=3,recalls=2):
    if sorted(order)!=list(range(len(MASKS))) or len(gaps)!=len(order) or any(type(x)!=int or x<1 for x in gaps) or any(type(v)!=int or v<0 for v in (ttl,service,cap,recalls)):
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
            end=clock+service
            for j,t in bank:
                if end-t<=ttl:
                    a=ask(j,cursor,tuple(x for x in bank if x!=(j,t)),r-1,end,"recall")
                    if a:return a
        return None
    return solve(ALL,0,(),cap,recalls,0)

def frontier():
    orders=tuple(permutations(range(len(MASKS))))
    return {d:tuple(sum(service_policy(o,clock_gaps(p),4,d) is not None for o in orders) for p in (0,2,5)) for d in range(4)}

if __name__=="__main__":
    import json
    print(json.dumps(frontier(),indent=2))
