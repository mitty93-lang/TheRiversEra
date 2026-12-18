from itertools import permutations,product
from diagnostic_selective_grace import fixture,instrumented,grace_win
PAIRS=((1,3),(2,3),(2,4))
def speed_sets():
    t,d,h=fixture()
    ref=tuple(o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True))
    flags=((0,2),(1,2),(2,2),(4,2))
    def select(pair,s):
        sched=tuple(tuple(max(1,g-(j in pair)) for j,g in enumerate(row)) for row in t)
        svc=d[:3]+(s,)+d[4:]
        return frozenset(o for o in ref if grace_win(o,sched,svc,6,flags))
    old=select((3,),2)
    return old,{(pair,s):select(pair,s) for pair,s in product(PAIRS,(0,1,2))}
if __name__=="__main__":
    old,sets=speed_sets()
    for (pair,s),w in sets.items():
        print(tuple(j+1 for j in pair),s,len(old-w),len(w-old))
