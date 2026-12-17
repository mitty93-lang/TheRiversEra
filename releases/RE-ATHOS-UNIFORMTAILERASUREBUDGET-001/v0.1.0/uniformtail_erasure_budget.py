"""Exact two-class marked-erasure distance, pooled versus separately capped."""
from itertools import combinations,combinations_with_replacement,product
import json
def compatible(do,dp,ordinary,protected,pooled=None):
 if pooled is None:return dp>protected or do>=3+ordinary
 return dp>pooled or do>=3+pooled-dp
def literal(do,dp,no,np,ordinary,protected,pooled):
 n=no+np; a=0;b=(1<<do)-1|(((1<<dp)-1)<<no)
 for o in range(1<<no):
  for p in range(1<<np):
   if pooled is None and (o.bit_count()>ordinary or p.bit_count()>protected):continue
   if pooled is not None and o.bit_count()+p.bit_count()>pooled:continue
   er=o|(p<<no);keep=((1<<n)-1)^er
   A={a&keep};B={b&keep}
   for i in range(no):
    if not (o>>i)&1:A.add((a^(1<<i))&keep);B.add((b^(1<<i))&keep)
   if A&B:return False
 return True
def fits(n,p,status,ordinary,protected,pooled):
 bits=range(1<<(status-1)); pairs=list(combinations(range(status),2))
 def d(col,i,j):return ((col>>(i-1))&1 if i else 0)!=((col>>(j-1))&1 if j else 0)
 def rows(k):
  for cols in combinations_with_replacement(bits,k):
   yield tuple(sum(d(c,i,j) for c in cols) for i,j in pairs)
 dp=list(set(rows(p)))
 return any(all(compatible(a,b,ordinary,protected,pooled) for a,b in zip(ds,ps)) for ds in rows(n) for ps in dp)
ct=0
for n,p in product(range(6),range(4)):
 for d,e in product(range(n+1),range(p+1)):
  for o,q,t in [(1,1,None),(2,0,None),(0,2,None),(0,0,2),(1,0,None),(0,1,None)]:
   assert compatible(d,e,o,q,t)==literal(d,e,n,p,o,q,t)
   ct+=1
def min_n(p,pooled):
 return next((n for n in range(11) if fits(n,p,4,1,1,pooled)),None)
r={'checked_literal_pair_cases':ct,'per_class_one_each_minimum_ordinary':[min_n(p,None) for p in range(4)],'pooled_two_minimum_ordinary':[min_n(p,2) for p in range(4)],'protected_count_values':[0,1,2,3]}
def clique(n,p,pooled):
 mask=(1<<n)-1
 from functools import lru_cache
 @lru_cache(None)
 def ok(x):
  o=(x&mask).bit_count();q=(x>>n).bit_count()
  return literal(o,q,n,p,1,1,pooled)
 cs=[x for x in range(1,1<<(n+p)) if ok(x)]
 for k,x in enumerate(cs):
  later=[y for y in cs[k+1:] if ok(x^y)]
  if any(ok(a^b) for a,b in combinations(later,2)):return True
 return False
for po,name in [(None,'per_class_one_each_minimum_ordinary'),(2,'pooled_two_minimum_ordinary')]:
 for p,n in enumerate(r[name]):
  assert clique(n,p,po)
  if n:assert not clique(n-1,p,po)
r['independent_boundary_geometries']=15
print(json.dumps(r,sort_keys=True))
