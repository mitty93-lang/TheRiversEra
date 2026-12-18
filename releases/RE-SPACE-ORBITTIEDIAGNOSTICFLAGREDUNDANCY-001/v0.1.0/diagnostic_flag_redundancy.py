"""Exact robust diagnostic policy with a bounded number of flipped gap flags."""
from functools import lru_cache
from itertools import combinations,permutations
from diagnostic_order import ALL,CLASSES,MASKS
from diagnostic_gap_flag import fixture,instrumented

def flagged(order,timetables,service,ttl,positions,threshold=3,budget=1):
    n=len(MASKS);positions=frozenset(positions)
    if sorted(order)!=list(range(n)) or not timetables or any(len(t)!=n or any(type(g)!=int or g<1 for g in t) for t in timetables) or len(service)!=n or any(type(x)!=int or x<0 for x in (*service,ttl,budget)) or type(threshold)!=int or threshold<1 or any(type(j)!=int or not 0<=j<n for j in positions):
        raise ValueError("valid finite model and nonnegative flag budget required")
    times=tuple((0,*[sum(t[:j+1]) for j in range(n)]) for t in timetables)
    @lru_cache(None)
    def advance(states,cursor):
        if cursor not in positions:return (states,)
        res=[]
        for symbol in (False,True):
            next_states=tuple(b-int(symbol!=(timetables[i][cursor]>=threshold)) if b>=0 else -1 for i,b in enumerate(states))
            if any(b>=0 for b in next_states):res.append(next_states)
        return tuple(res)
    @lru_cache(None)
    def win(w,states,cursor,bank,k,r,delay):
        if any(not w & ~c for c in CLASSES):return True
        if not k:return False
        def ask(j,scan,b,left,elapsed,posteriors):
            yes=w & MASKS[order[j]];no=w ^ yes
            return bool(yes and no and all(win(child,a,scan,b,k-1,left,elapsed)
                                           for a in posteriors for child in (yes,no)))
        if cursor<n:
            a=advance(states,cursor)
            if ask(cursor,cursor+1,bank,r,delay,a):return True
            if all(win(w,z,cursor+1,bank+((cursor,delay),),k,r,delay) for z in a):return True
        if r:
            for j,old in bank:
                add=service[order[j]]
                if all(b<0 or times[i][cursor]-times[i][j]+delay+add-old<=ttl for i,b in enumerate(states)):
                    if ask(j,cursor,tuple(x for x in bank if x!=(j,old)),r-1,delay+add,(states,)):return True
        return False
    return win(ALL,(budget,)*len(timetables),0,(),3,2,0)

def survey():
    t,ds,ttl=fixture()
    informed=tuple(o for o in permutations(range(6)) if instrumented(o,t,ds,ttl,informed=True))
    return {ss:sum(flagged(o,t,ds,ttl,ss) for o in informed)
            for k in range(4) for ss in combinations(range(6),k)}

if __name__=="__main__":
    import json
    print(json.dumps({str(p):n for p,n in survey().items()},indent=2))
