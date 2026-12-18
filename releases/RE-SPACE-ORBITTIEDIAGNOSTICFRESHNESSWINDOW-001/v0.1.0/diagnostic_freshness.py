"""Finite shelf life of deferred diagnostic options in a fixed checklist."""
from functools import lru_cache
from itertools import permutations
from diagnostic_order import ALL, CLASSES, MASKS

def fresh_policy(order,check_cap,recalls,window):
    if sorted(order)!=list(range(len(MASKS))) or any(type(v)!=int or v<0 for v in (check_cap,recalls,window)):
        raise ValueError("valid order and nonnegative integer bounds required")
    @lru_cache(None)
    def visit(worlds,cursor,bank,k,r):
        for label,mask in enumerate(CLASSES):
            if not worlds & ~mask:return ("plan",label)
        if not k:return None
        def canonical(pos,pending):
            return pending & ~((1<<max(0,pos-window))-1)
        def ask(pos,next_pos,pending,left,kind):
            yes=worlds & MASKS[order[pos]];no=worlds ^ yes
            if not yes or not no:return None
            pending=canonical(next_pos,pending)
            a=visit(no,next_pos,pending,k-1,left)
            if a is not None:
                b=visit(yes,next_pos,pending,k-1,left)
                if b is not None:return (kind,pos,a,b)
            return None
        if cursor<len(order):
            hit=ask(cursor,cursor+1,bank,r,"ask")
            if hit:return hit
            hit=visit(worlds,cursor+1,canonical(cursor+1,bank|(1<<cursor)),k,r)
            if hit:return ("pass",cursor,hit)
        if r:
            for j in range(max(0,cursor-window),cursor):
                if bank>>j&1:
                    hit=ask(j,cursor,bank^(1<<j),r-1,"recall")
                    if hit:return hit
        return None
    return visit(ALL,0,0,check_cap,recalls)

def frontier():
    orders=tuple(permutations(range(len(MASKS))))
    return {(r,w):sum(fresh_policy(o,3,r,w) is not None for o in orders)
            for r in (1,2) for w in range(7)}

if __name__=="__main__":
    for (r,w),n in frontier().items():print(r,w,n)
