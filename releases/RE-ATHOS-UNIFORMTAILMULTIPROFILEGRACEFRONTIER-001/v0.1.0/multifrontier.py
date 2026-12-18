"""Robust grace reserve for two complete deadline profiles."""
from functools import cache
from fractions import Fraction

def frontier(words,weights,prices,deadlines,cap):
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
 entries=best(tuple(range(n)),0)
 if not entries:return None
 floors=tuple(min(x[i] for x,_ in entries) for i in range(len(deadlines)))
 scores={}
 for vector,tags in entries:
  reserve,cost=vector[:-1],vector[-1]
  point=max(reserve),max(g-f for g,f in zip(reserve,floors)),cost
  witness=(reserve,tuple(t for _,t in tags))
  if point not in scores or witness<scores[point]:scores[point]=witness
 return dict(floors=floors,frontier=tuple((cap,r,Fraction(c,sum(weights)),witness) for (cap,r,c),witness in prune(scores)))
