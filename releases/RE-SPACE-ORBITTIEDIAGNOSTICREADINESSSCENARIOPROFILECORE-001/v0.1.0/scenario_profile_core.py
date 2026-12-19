from itertools import combinations
from priority_scenarios import select
def smallest_common_core(plan,profiles,scenarios):
    profiles=tuple(profiles);scenarios=tuple(map(dict,scenarios))
    if not profiles or not scenarios:raise ValueError("nonempty profiles and scenarios required")
    def solve(ids):
        active=[scenarios[i] for i in ids] or [{}]
        return tuple(select(plan,price,w,quotas,count,score,active)
                     for price,w,quotas,count,score in profiles)
    def prices(results):
        return tuple(None if r is None else r[0] for r in results)
    all_ids=tuple(range(len(scenarios)))
    original=solve(all_ids); target=prices(original)
    for size in range(len(scenarios)):
        for ids in combinations(all_ids,size):
            if prices(solve(ids))==target:return original,ids
    return original,all_ids
