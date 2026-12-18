"""Fixed-order diagnosis with a budget for recalling previously deferred checks."""
from functools import lru_cache
from itertools import permutations
from diagnostic_order import ALL, CLASSES, MASKS

def recall_policy(order, cap, recall):
    if not isinstance(cap,int) or not isinstance(recall,int) or min(cap,recall)<0 or sorted(order)!=list(range(len(MASKS))):
        raise ValueError("permutation and nonnegative integer budgets required")
    @lru_cache(None)
    def solve(worlds,i,bank,k,b):
        for y,c in enumerate(CLASSES):
            if not worlds & ~c:
                return ("plan",y)
        if not k:
            return None
        moves=[]
        if i<len(order):
            j=order[i]
            moves.append((j,i+1,bank,b,"ask"))
        if b:
            moves.extend((j,i,bank ^ (1<<j),b-1,"recall") for j in order if bank>>j&1)
        for j,pos,pending,left,kind in moves:
            yes=worlds & MASKS[j]
            no=worlds ^ yes
            if no and yes:
                a=solve(no,pos,pending,k-1,left)
                if a is not None:
                    c=solve(yes,pos,pending,k-1,left)
                    if c is not None:
                        return (kind,j,a,c)
        if i<len(order):
            return solve(worlds,i+1,bank | (1<<order[i]),k,b)
        return None
    return solve(ALL,0,0,cap,recall)

def counts():
    orders=tuple(permutations(range(len(MASKS))))
    return {(k,b):sum(recall_policy(o,k,b) is not None for o in orders)
            for k in (2,3,4) for b in (0,1,2)}

if __name__=="__main__":
    for (k,b),n in counts().items(): print(k,b,n)
    print(recall_policy(tuple(range(len(MASKS))),3,1))
