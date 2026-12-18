def vertex_maximum(bounds,groups):
 from fractions import Fraction as F
 from itertools import combinations
 n=len(bounds);limits=[]
 for ids,lo,hi in [((i,),a,b) for i,(a,b) in enumerate(bounds)]+list(groups):
  e=tuple(F(j in ids) for j in range(n))
  limits.extend(((e,F(hi)),(tuple(-v for v in e),-F(lo))))
 def linear(eq):
  a=[list(row)+[v] for row,v in eq]
  for j in range(n):
   k=next((k for k in range(j,n) if a[k][j]),None)
   if k is None:return None
   a[j],a[k]=a[k],a[j];t=a[j][j];a[j]=[x/t for x in a[j]]
   for k in range(n):
    if k!=j:
     t=a[k][j];a[k]=[x-t*y for x,y in zip(a[k],a[j])]
  return tuple(row[-1] for row in a)
 vertices=set();total=(tuple(F(1) for _ in bounds),F(1))
 for selected in combinations(limits,n-1):
  x=linear((total,*selected))
  if x is not None and all(sum(a*b for a,b in zip(row,x))<=v for row,v in limits):vertices.add(x)
 if not vertices:raise ValueError("infeasible probability constraints")
 return lambda losses:max(sum(p*l for p,l in zip(x,losses)) for x in vertices)

"""Exact worst benchmark-relative tail score over a preference interval."""
from functools import cache
from fractions import Fraction

def preference_frontier(words,weights,prices,deadlines,cap,wide,rare,wide_target,rare_target,lo,hi,bounds,groups):
 n=len(weights)
 if not n or not words or not deadlines or any(len(x)!=n for x in deadlines) or len(prices)!=2:
  raise ValueError("aligned deadline-profile input required")
 if any(not isinstance(w,str) or len(w)!=n for w in words) or len(set(words))!=len(words):
  raise ValueError("distinct words, one state per position required")
 if any(type(v)!=int or v<1 for v in (*weights,*prices,cap)) or any(type(v)!=int or v<0 for d in deadlines for v in d):
  raise ValueError("integer prices and positive weights with nonnegative targets required")
 @cache
 def valid(ids):
  receipts={}
  for i in ids:
   for w in words: receipts.setdefault(w[:i]+w[i+1:],set()).add(w)
  return max(map(len,receipts.values()))<=cap
 def prune(d):
  return tuple((k,v) for k,v in sorted(d.items()) if not any(j!=k and all(a<=b for a,b in zip(j,k)) for j in d))
 @cache
 def best(ids,paid):
  if valid(ids):
   x=tuple(sum(max(0,paid-d[i]) for i in ids) for d in deadlines)
   return (((*x,paid*sum(weights[i] for i in ids)),tuple((i,"") for i in ids)),)
  d={}
  for mask in range(1,(1<<len(ids))-1):
   a=tuple(j for i,j in enumerate(ids) if mask>>i&1);b=tuple(j for i,j in enumerate(ids) if not mask>>i&1)
   for X,U in best(a,paid+prices[0]):
    for Y,V in best(b,paid+prices[1]):
     k=tuple(x+y for x,y in zip(X,Y));t=tuple(sorted([(i,"0"+s) for i,s in U]+[(i,"1"+s) for i,s in V]))
     if k not in d or t<d[k]:d[k]=t
  return prune(d)
 from itertools import combinations_with_replacement
 wide,rare,wide_target,rare_target,lo,hi=map(Fraction,(wide,rare,wide_target,rare_target,lo,hi))
 if not 0<rare<wide<=1 or not 0<=lo<=hi<=1 or min(wide_target,rare_target)<0:
  raise ValueError("ordered tail masses, nonnegative targets and valid weight interval required")
 groups=tuple(groups);vertex_maximum(bounds,groups)
 @cache
 def worst_tail(v,q):
  levels=((wide,1-q),(rare,q))
  out=[]
  for cut in combinations_with_replacement(sorted(set(v)),len(levels)):
   extra=[]
   for t,(beta,weight) in zip(cut,levels):
    greater=tuple(i for i,x in enumerate(v) if x>t)
    equal_or_greater=tuple(i for i,x in enumerate(v) if x>=t)
    extra.append((equal_or_greater,beta,1))
    if greater:extra.append((greater,0,beta))
   try:rate=vertex_maximum(bounds,groups+tuple(dict.fromkeys(extra)))
   except ValueError:continue
   const=sum(t*w for t,(_,w) in zip(cut,levels))
   coeff=tuple(sum(w*max(0,x-t)/beta for t,(beta,w) in zip(cut,levels)) for x in v)
   out.append(const+rate(coeff))
  return max(out)-(1-q)*wide_target-q*rare_target
 entries=best(tuple(range(n)),0)
 d={}
 for vector,tags in entries:
  v,c=vector[:-1],vector[-1]
  key=max(worst_tail(v,lo),worst_tail(v,hi)),c
  witness=(v,tuple(t for _,t in tags))
  if key not in d or witness<d[key]:d[key]=witness
 keep=[]
 for (loss,c),w in sorted(d.items()):
  if not keep or Fraction(c,sum(weights))<keep[-1][1]:
   keep.append((loss,Fraction(c,sum(weights)),w))
 return tuple(keep)

if __name__ == "__main__":
 import json
 from fractions import Fraction as F
 W=("0000","1000","0100","0010","0001")
 D=tuple(tuple((3*i*j+2*i+j)%9 for i in range(4)) for j in range(4))
 B=tuple((F(a,10),F(b,10)) for a,b in ((1,4),(1,4),(1,4),(1,4)))
 hi=F(4,5);lo=F(1,5)
 args=(W,(8,1,1,1),(1,3),D,2,F(1,2),F(1,5),2,2)
 out={n:preference_frontier(*args,a,b,B,()) for n,a,b in (("fixed_half",F(1,2),F(1,2)),("interval",lo,hi))}
 print(json.dumps(out,indent=2,default=str))
