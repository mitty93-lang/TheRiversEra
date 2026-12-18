"""Exact minimum reporter counts when all timing flags share one threshold."""
from itertools import combinations,permutations
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_hybrid_flags import hybrid

def minimum_uniform():
    schedules,service,ttl=fixture()
    orders=tuple(o for o in permutations(range(6)) if instrumented(o,schedules,service,ttl,informed=True))
    witness=(0,2,5,4,1,3)
    assert witness in orders
    def wins(o,sites,cut):
        return hybrid(o,schedules,service,ttl,tuple((j,cut) for j in sites))
    out={}
    # Gaps range from one to four; 5 represents every threshold above four.
    for threshold in range(1,6):
        if not wins(witness,tuple(range(6)),threshold):
            out[threshold]=(None,())
            continue
        for size in range(7):
            winners=tuple(sites for sites in combinations(range(6),size)
                          if wins(witness,sites,threshold) and all(wins(o,sites,threshold) for o in orders))
            if winners:
                out[threshold]=size,winners
                break
        else:
            out[threshold]=(None,())
    return out

if __name__=="__main__":
    import json
    print(json.dumps(minimum_uniform(),indent=2))
