from fractions import Fraction as F
from cohort_triage import groups
def select(plan,price,weights,minimums,min_cases,min_priority,drop):
 price=F(price);weights=dict(weights);minimums=dict(minimums);roster=tuple(groups(plan))
 keys={(a,b) for a,b,n in roster}
 if price<=0 or set(weights)!=keys or not set(minimums)<=keys:raise ValueError("positive price and exact known groups required")
 if any(type(x)!=int or x<0 for x in (*weights.values(),*minimums.values(),min_cases,min_priority,drop)):raise ValueError("nonnegative integer targets required")
 states={(0,0,0):(F(0),())}
 roster=sorted(roster,key=lambda entry:(-weights[entry[:2]],entry[:2]))
 for a,b,n in roster:
  minimum=minimums.get((a,b),0)
  start=minimum+drop if minimum else 0
  if start>n:return None
  after={};cost=price*a+b;w=weights[a,b]
  for (lost,count,score),(paid,chosen) in states.items():
   for t in range(start,n+1):
    erased=min(t,drop-lost);retained=t-erased
    key=(lost+erased,min(min_cases,count+retained),min(min_priority,score+w*retained))
    new=(paid+t*cost,chosen+((a,b,t),))
    if key not in after or new<after[key]:after[key]=new
  states=after
 best=min((v for (lost,c,s),v in states.items() if c==min_cases and s==min_priority),default=None)
 if best is None:return None
 return best[0],tuple(x for x in best[1] if x[2])
