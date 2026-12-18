def vertex_minimum(bounds,groups):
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
 return lambda covered:min(sum(x[i] for i in covered) for x in vertices)

"""Robust grace reserve for two complete deadline profiles."""
from functools import cache
from fractions import Fraction

def crossing(words,weights,prices,deadlines,cap,budget,bounds,groups):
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
 if type(budget) is not int or budget<0:raise ValueError('nonnegative integer reserve required')
 bounds=tuple((Fraction(l),Fraction(u)) for l,u in bounds)
 if len(bounds)!=len(deadlines) or any(not 0<=l<=u<=1 for l,u in bounds) or not sum(l for l,u in bounds)<=1<=sum(u for l,u in bounds):
  raise ValueError("feasible probability bounds required")
 lower_mass=cache(vertex_minimum(bounds,groups))
 entries=best(tuple(range(n)),0)
 d={}
 for vector,tags in entries:
  v,c=vector[:-1],vector[-1]
  covered=tuple(i for i,g in enumerate(v) if g<=budget)
  mass=lower_mass(covered)
  key=mass,c
  witness=(v,tuple(t for _,t in tags),covered)
  if key not in d or witness<d[key]:d[key]=witness
 keep=[]
 for (hits,c),witness in sorted(d.items(),key=lambda kv:(-kv[0][0],kv[0][1])):
  if not keep or Fraction(c,sum(weights))<keep[-1][1]:
   keep.append((hits,Fraction(c,sum(weights)),witness))
 return tuple(keep)
