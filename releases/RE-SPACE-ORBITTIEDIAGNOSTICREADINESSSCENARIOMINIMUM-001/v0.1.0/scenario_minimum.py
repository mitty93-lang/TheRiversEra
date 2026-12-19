from itertools import combinations
from scenario_core import core
from priority_scenarios import select
def minimum_core(plan,price,weights,minimums,min_cases,min_priority,scenarios):
    rows=tuple(dict(s) for s in scenarios)
    full,upper=core(plan,price,weights,minimums,min_cases,min_priority,rows)
    cost=None if full is None else full[0]
    for size in range(len(upper)):
        for ids in combinations(range(len(rows)),size):
            trial=select(plan,price,weights,minimums,min_cases,min_priority,[rows[i] for i in ids] or [{}])
            if (None if trial is None else trial[0])==cost:return full,ids
    return full,upper
