from fractions import Fraction as F
from cohort_triage import groups
def frontier(plan,price,weights):
 price=F(price); weights=dict(weights); roster=tuple(sorted(groups(plan)))
 if price<=0 or set(weights)!={(a,b) for a,b,n in roster} or any(type(w)!=int or w<0 for w in weights.values()):
  raise ValueError("positive price and exact nonnegative priority by script type required")
 result=((F(0),0),)
 for a,b,n in roster:
  w=weights[a,b];c=price*a+b
  proposed={(paid+k*c,score+k*w) for paid,score in result for k in range(n+1)}
  best=-1;next_front=[]
  for cost,score in sorted(proposed,key=lambda z:(z[0],-z[1])):
   if score>best:
    next_front.append((cost,score));best=score
  result=tuple(next_front)
 return result
def budget_for(points,priority):
 if type(priority)!=int or priority<0:raise ValueError("nonnegative integer priority required")
 lo,hi=0,len(points)
 while lo<hi:
  mid=(lo+hi)//2
  if points[mid][1]>=priority:hi=mid
  else:lo=mid+1
 return None if lo==len(points) else points[lo][0]
