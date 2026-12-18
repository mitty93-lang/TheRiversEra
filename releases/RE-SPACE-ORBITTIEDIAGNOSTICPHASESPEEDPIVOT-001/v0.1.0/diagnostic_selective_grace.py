"""Exact robust diagnostic policy with a bounded number of flipped and visibly erased gap flags."""
from functools import lru_cache
from itertools import combinations,permutations
from diagnostic_order import ALL,CLASSES,MASKS
from diagnostic_gap_flag import fixture,instrumented

def grace_win(order,timetables,service,ttl,monitors,protected=(),flips=1,erasures=1):
    n=len(MASKS);monitors=dict(monitors);protected=frozenset(protected)
    if sorted(order)!=list(range(n)) or not timetables or any(len(t)!=n or any(type(g)!=int or g<1 for g in t) for t in timetables) or len(service)!=n or any(type(x)!=int or x<0 for x in (*service,ttl,flips,erasures)) or any(type(j)!=int or not 0<=j<n for j in protected) or any(type(j)!=int or not 0<=j<n or type(t)!=int or t<1 for j,t in monitors.items()):
        raise ValueError("valid finite model and nonnegative flag budget required")
    times=tuple((0,*[sum(t[:j+1]) for j in range(n)]) for t in timetables)
    @lru_cache(None)
    def advance(states,cursor):
        if cursor not in monitors:return (states,)
        res=[]
        for symbol in (False,True,None):
            next_states=[]
            for i,(f,e) in enumerate(states):
                f-=int(symbol is not None and symbol!=(timetables[i][cursor]>=monitors[cursor]))
                e-=int(symbol is None)
                next_states.append((f,e) if f>=0 and e>=0 else (-1,-1))
            if any(f>=0 for f,e in next_states):res.append(tuple(next_states))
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
                if all(b[0]<0 or times[i][cursor]-times[i][j]+delay+add-old<=ttl+int(order[j] in protected) for i,b in enumerate(states)):
                    if ask(j,cursor,tuple(x for x in bank if x!=(j,old)),r-1,delay+add,(states,)):return True
        return False
    return win(ALL,((flips,erasures),)*len(timetables),0,(),3,2,0)

QUAD_WITNESSES=((0,2,5,3,1,4),(5,0,1,4,3,2),(0,4,5,2,3,1))
FIVE_WITNESSES={
 (0,1,2,3,4):(0,2,5,3,1,4),
 (0,1,2,3,5):(0,2,5,4,1,3),
 (0,1,2,4,5):(0,2,4,3,1,5),
 (0,1,3,4,5):(0,4,5,2,3,1),
 (0,2,3,4,5):(0,1,3,2,4,5),
}
WINNER=(1,2,3,4,5)

def report():
    t,d,age=fixture()
    full=tuple(o for o in permutations(range(6)) if instrumented(o,t,d,age,informed=True))
    monitors=tuple((j,2) for j in (0,1,2,4))
    def w(o,chosen):
        return grace_win(o,t,d,6,monitors,chosen)
    if not set(QUAD_WITNESSES+tuple(FIVE_WITNESSES.values()))<=set(full):raise RuntimeError("bad eligibility")
    if not all(any(not w(o,p) for o in QUAD_WITNESSES) for p in combinations(range(6),4)):
        raise RuntimeError("incomplete size-four certificate")
    if not all(not w(o,p) for p,o in FIVE_WITNESSES.items()):raise RuntimeError("incomplete size-five certificate")
    return dict(reference=len(full),baseline=sum(w(o,()) for o in full),
                singleton=tuple(sum(w(o,(j,)) for o in full) for j in range(6)),
                minimum=5,protected=WINNER,winning=sum(w(o,WINNER) for o in full))

if __name__=="__main__":
    import json
    print(json.dumps(report(),indent=2))
