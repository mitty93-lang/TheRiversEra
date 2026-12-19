from itertools import permutations
from diagnostic_selective_grace import fixture,instrumented,grace_win
PAIRS=((1,3),(2,3),(2,4))
def scenarios():
    t,d,h=fixture()
    ref=tuple(o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True))
    flags=((0,2),(1,2),(2,2),(4,2))
    patterns=set(PAIRS)|{(j,) for p in PAIRS for j in p}
    results={}
    for p in sorted(patterns):
        sched=tuple(tuple(max(1,g-(j in p)) for j,g in enumerate(row)) for row in t)
        results[p]=frozenset(o for o in ref if grace_win(o,sched,d,6,flags))
    return results
def guarantee(sets):
    return {p:sets[p]&sets[(p[0],)]&sets[(p[1],)] for p in PAIRS}
if __name__=="__main__":
    sets=scenarios()
    old=sets[(3,)]
    for p,w in guarantee(sets).items():
        print(tuple(j+1 for j in p),len(sets[p]),len(w),len(old-w),len(w-old))
