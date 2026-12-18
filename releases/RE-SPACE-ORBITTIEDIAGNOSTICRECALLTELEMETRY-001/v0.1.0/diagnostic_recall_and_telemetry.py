"""Compare one expedited recall line and robust timing telemetry on a frozen order set."""
from itertools import permutations
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_hybrid_flags import hybrid

def report():
    t,ds,reference_age=fixture()
    baseline=tuple(o for o in permutations(range(6)) if instrumented(o,t,ds,reference_age,informed=True))
    flags=tuple((j,2) for j in (0,1,2,4))
    result={}
    for line in (None,*(j for j,v in enumerate(ds) if v>0)):
        speed=tuple(0 if j==line else v for j,v in enumerate(ds))
        result[line]={age:tuple(sum(hybrid(o,t,speed,age,obs) for o in baseline) for obs in ((),flags))
                      for age in (5,6,7)}
    return result

if __name__=="__main__":
    import json
    print(json.dumps(report(),indent=2))
