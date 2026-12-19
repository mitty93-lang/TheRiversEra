from priority_scenarios import select
def core(plan,price,weights,minimums,min_cases,min_priority,scenarios):
    original=tuple(dict(s) for s in scenarios)
    if not original:raise ValueError("at least one supplied scenario required")
    def run(ids):
        return select(plan,price,weights,minimums,min_cases,min_priority,[original[i] for i in ids] or [{}])
    def optimum(out):
        return None if out is None else out[0]
    all_ids=list(range(len(original)))
    full=run(all_ids)
    target=optimum(full)
    keep=all_ids[:]
    for i in all_ids:
        candidate=[j for j in keep if j!=i]
        if optimum(run(candidate))==target:
            keep=candidate
    return full,tuple(keep)
