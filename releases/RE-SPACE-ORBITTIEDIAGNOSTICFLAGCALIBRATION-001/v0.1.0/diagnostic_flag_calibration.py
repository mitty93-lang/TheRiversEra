"""Search timing monitor placement and one threshold recalibration."""
from itertools import combinations,permutations
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_hybrid_flags import hybrid

def designs():
    for bank in combinations(range(6),4):
        yield tuple((j,3) for j in bank)
        for j in bank:
            for threshold in (2,4):
                yield tuple((k,threshold if j==k else 3) for k in bank)

def survey():
    t,d,h=fixture()
    informed=tuple(o for o in permutations(range(6)) if instrumented(o,t,d,h,informed=True))
    witness=(0,2,5,4,1,3)
    assert witness in informed
    survivors=tuple(a for a in designs() if hybrid(witness,t,d,h,a))
    full=tuple(a for a in survivors if all(hybrid(o,t,d,h,a) for o in informed))
    homogeneous={q:sum(hybrid(o,t,d,h,tuple((k,q) for k in range(6))) for o in informed) for q in (2,3,4)}
    return survivors,full,homogeneous

if __name__=="__main__":
    import json
    print(json.dumps(survey(),indent=2))
