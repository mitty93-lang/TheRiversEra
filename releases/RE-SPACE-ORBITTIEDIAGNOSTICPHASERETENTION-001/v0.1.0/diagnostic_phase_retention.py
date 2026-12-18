from itertools import permutations,product
from diagnostic_selective_grace import fixture,instrumented,grace_win

def candidates():
    t,d,h=fixture()
    ref=[o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True)]
    flags=tuple((j,2) for j in (0,1,2,4))
    def survey(p,cut,serv):
        tt=tuple(tuple(max(1,x-cut) if j==p else x for j,x in enumerate(row)) for row in t)
        return frozenset(o for o in ref if grace_win(o,tt,serv,6,flags,()))
    old=survey(3,1,d)
    faster=tuple(1 if j==3 else x for j,x in enumerate(d))
    return old,{(j,n):survey(j,n,faster) for j,n in product(range(6),(1,2))}

def pareto(old,options):
    vectors={key:(len(old-v),len(v-old)) for key,v in options.items()}
    return {key:v for key,v in vectors.items() if not any(w!=v and w[0]<=v[0] and w[1]>=v[1] for w in vectors.values())}
if __name__=="__main__":print(pareto(*candidates()))
