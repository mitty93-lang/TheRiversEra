"""Certificate for a recall-expiry ceiling and a unique minimal blind substitute."""
from itertools import combinations,permutations
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_hybrid_flags import hybrid

def report():
    t,ds,ttl=fixture()
    baseline=tuple(o for o in permutations(range(6)) if instrumented(o,t,ds,ttl,informed=True))
    candidates=tuple(j for j,d in enumerate(ds) if d)
    def speed(group):
        return tuple(0 if j in group else d for j,d in enumerate(ds))
    def count(group,age):
        return sum(hybrid(o,t,speed(group),age,()) for o in baseline)
    upper={age:sum(instrumented(o,t,speed(candidates),age,informed=True) for o in baseline) for age in (5,6,7)}
    one={age:count((3,),age) for age in (5,6,7)}
    blind={g:count(g,7) for k in range(3) for g in combinations(candidates,k)}
    return upper,one,blind

if __name__=="__main__":
    import json
    a,b,c=report()
    print(json.dumps(dict(upper=a,one_upgrade=b,blind_age_seven={str(g):n for g,n in c.items()}),indent=2))
