from tail_preference_ticket_rest_placement import earliest_with_placement
def allocations(total,sites):
    if sites==0:
        if total==0: yield ()
    elif sites==1:
        yield (total,)
    else:
        for first in range(total+1):
            for tail in allocations(total-first,sites-1):
                yield (first,)+tail
def frontier(k,lower,regular,exception,count,budget,target):
    if type(count)!=int or count<1 or type(budget)!=int or budget<0:
        raise ValueError("positive exception count and nonnegative volume budget required")
    regular=tuple(regular);rows=[]
    for spent in range(budget+1):
        trials=[(earliest_with_placement(k,lower,regular,exception,plan+(0,),target),plan)
                for plan in allocations(spent,count-1)]
        feasible=[(x,p) for x,p in trials if x is not None]
        if feasible:
            best=min(x for x,p in feasible)
            rows.append((spent,best,tuple(p for x,p in feasible if x==best)))
    return tuple(rows)
if __name__=="__main__":
    print(frontier(3,6,(3,6),1,3,6,"3/10"))
