from itertools import permutations,combinations
from diagnostic_selective_grace import fixture,instrumented,grace_win
def pair_sets():
    schedules,services,h=fixture()
    ref=tuple(o for o in permutations(range(6)) if instrumented(o,schedules,services,h,informed=True))
    flags=tuple((j,2) for j in (0,1,2,4))
    fast=tuple(1 if j==3 else v for j,v in enumerate(services))
    def set_for(phases,svc):
        times=tuple(tuple(max(1,g-(j in phases)) for j,g in enumerate(row)) for row in schedules)
        return frozenset(o for o in ref if grace_win(o,times,svc,6,flags))
    old=set_for((3,),services)
    return old,{p:set_for(p,fast) for p in combinations(range(6),2)}
def frontier(old, options):
    vectors={p:(len(old-s),len(s-old)) for p,s in options.items()}
    return {p:v for p,v in vectors.items() if not any(w!=v and w[0]<=v[0] and w[1]>=v[1] for w in vectors.values())}
if __name__=="__main__":
    old,options=pair_sets()
    print(len(old),frontier(old,options))
