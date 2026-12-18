"""Choose a single elapsed-gap readout under unknown diagnostic timetables."""
from functools import lru_cache
from itertools import permutations
from diagnostic_order import ALL, CLASSES, MASKS

def instrumented(order,timetables,service,ttl,monitors=(),informed=False,cap=3,recalls=2):
    n=len(MASKS)
    monitors=dict(monitors)
    if any(type(p)!=int or not 0<=p<n or type(u)!=int or u<0 for p,u in monitors.items()):
        raise ValueError("each monitor needs a checklist position and nonnegative threshold")
    if sorted(order)!=list(range(n)) or len(service)!=n or not timetables or any(len(t)!=n or any(type(g)!=int or g<1 for g in t) for t in timetables) or any(type(x)!=int or x<0 for x in (*service,ttl,cap,recalls)):
        raise ValueError("valid order, timetables, service durations and observation mode required")
    ticks=tuple((0,*[sum(t[:i+1]) for i in range(n)]) for t in timetables)
    @lru_cache(None)
    def run(worlds,ids,cursor,bank,k,r,delay):
        if any(not worlds & ~c for c in CLASSES):return True
        if not k:return False
        def completes(j,start_extra,cost):
            return all(ticks[i][cursor]-ticks[i][j]+delay-start_extra+cost<=ttl for i in ids)
        def ask(j,pos,new_bank,left,extra,groups):
            one=worlds & MASKS[order[j]];no=worlds ^ one
            # A constant forward observation can be replaced by a free pass.
            return bool(one and no and all(run(u,group,pos,new_bank,k-1,left,extra)
                                         for u in (one,no) for group in groups))
        if cursor<n:
            if cursor not in monitors:
                groups=(ids,)
            else:
                by={}
                threshold=monitors[cursor]
                for i in ids:
                    gap=timetables[i][cursor]
                    by.setdefault(gap if not threshold else int(gap>=threshold),[]).append(i)
                groups=tuple(tuple(g) for g in by.values())
            if ask(cursor,cursor+1,bank,r,delay,groups):return True
            if all(run(worlds,g,cursor+1,bank+((cursor,delay),),k,r,delay) for g in groups):return True
        if r:
            for j,extra in bank:
                cost=service[order[j]]
                if completes(j,extra,cost) and ask(j,cursor,tuple(x for x in bank if x!=(j,extra)),r-1,delay+cost,(ids,)):
                    return True
        return False
    if informed:
        return all(run(ALL,(i,),0,(),cap,recalls,0) for i in range(len(timetables)))
    return run(ALL,tuple(range(len(timetables))),0,(),cap,recalls,0)


def fixture():
    return ((1,2,4,1,1,3),(1,3,4,2,1,1),(4,1,1,2,3,1)),(2,0,2,2,2,0),7

def report():
    schedules,service,ttl=fixture()
    orders=tuple(o for o in permutations(range(6)) if instrumented(o,schedules,service,ttl,informed=True))
    blind=sum(instrumented(o,schedules,service,ttl) for o in orders)
    return dict(informed=len(orders),blind=blind,
                positions=[tuple(sum(instrumented(o,schedules,service,ttl,((p,c),)) for o in orders)
                                 for c in (0,2,3,4)) for p in range(6)])

if __name__=="__main__":
    import json
    print(json.dumps(report(),indent=2))
