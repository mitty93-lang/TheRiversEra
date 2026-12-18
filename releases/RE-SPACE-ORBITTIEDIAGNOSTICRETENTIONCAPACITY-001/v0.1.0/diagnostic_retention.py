"""Exact deferred-check retention capacity on the OrbitTie fixture."""
from functools import lru_cache
from itertools import permutations
from diagnostic_order import ALL, CLASSES, MASKS

def retained_policy(order, check_cap, recalls, slots):
    if sorted(order)!=list(range(len(MASKS))) or any(type(v)!=int or v<0 for v in (check_cap,recalls,slots)):
        raise ValueError("valid order and nonnegative integer caps required")
    @lru_cache(None)
    def visit(s,i,held,k,r):
        for c,label in zip(CLASSES,range(len(CLASSES))):
            if not s & ~c:return ("plan",label)
        if k==0:return None
        def ask(j,next_i,keep,left,action):
            yes=s & MASKS[j];no=s ^ yes
            if yes and no:
                x=visit(no,next_i,keep,k-1,left)
                if x is not None:
                    y=visit(yes,next_i,keep,k-1,left)
                    if y is not None:return (action,j,x,y)
            return None
        if i<len(order):
            j=order[i]
            a=ask(j,i+1,held,r,"ask")
            if a:return a
            a=visit(s,i+1,held,k,r)
            if a:return ("discard",j,a)
            if r and slots:
                options=(None,) if held.bit_count()<slots else tuple(x for x in order if held>>x&1)
                for evict in options:
                    keep=held if evict is None else held ^ (1<<evict)
                    a=visit(s,i+1,keep|(1<<j),k,r)
                    if a:return ("retain",j,evict,a)
        if r:
            for j in order:
                if held>>j&1:
                    a=ask(j,i,held^(1<<j),r-1,"recall")
                    if a:return a
        return None
    return visit(ALL,0,0,check_cap,recalls)

def frontier():
    orders=tuple(permutations(range(len(MASKS))))
    return {(r,c):sum(retained_policy(o,3,r,c) is not None for o in orders)
            for r in (1,2) for c in range(5)}

if __name__=="__main__":
    for (r,c),n in frontier().items():print(r,c,n)
