"""Robust grace reserve for two complete deadline profiles."""
from functools import cache
from fractions import Fraction

def nested(words,weights,prices,deadlines,cap,budget,bounds,hierarchy):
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
 def leaf_ids(node):
  if type(node) is int:return [node]
  kids,lo,hi=node
  if not kids or not 0<=Fraction(lo)<=Fraction(hi)<=1:raise ValueError('invalid hierarchy node')
  return [v for child in kids for v in leaf_ids(child)]
 if sorted(leaf_ids(hierarchy))!=list(range(len(bounds))):raise ValueError('hierarchy must account for each profile once')
 def envelope(node, covered):
  if type(node) is int:
   lo,hi=bounds[node];x=node in covered
   return lo,hi,lo if x else Fraction(0),Fraction(0) if x else hi-lo
  kids,a,b=node
  pieces=[envelope(t,covered) for t in kids]
  lo0,hi0,base,free=(sum(p[i] for p in pieces) for i in range(4))
  lo,hi=max(Fraction(a),lo0),min(Fraction(b),hi0)
  if lo>hi:raise ValueError('inconsistent hierarchy bounds')
  shift=lo-lo0
  return lo,hi,base+max(0,shift-free),min(hi-lo,max(0,free-shift))
 def lower_mass(covered):
  lo,hi,base,free=envelope(hierarchy,covered)
  if not lo<=1<=hi:raise ValueError('root mass one infeasible')
  return base+max(0,1-lo-free)
 lower_mass(())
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
