import unittest,itertools
from fractions import Fraction as F
from tree_oracle import labeled
from interval_mass import interval_strata
class Oracle(unittest.TestCase):
 def test_grid(self):
  w=("0000","1000","0100","0010","0001");count=0
  bounds=((0,6),(0,6),(1,8),(1,8))
  for seed,p,cap,B in itertools.product(range(4),((1,3),(3,1)),(1,2,3),(1,4)):
   G=(((0,1),2+seed,7),((2,3),3,8-seed))
   ps=[a for a in itertools.product(*(range(x,y+1) for x,y in bounds)) if sum(a)==10 and all(lo<=sum(a[i] for i in ix)<=hi for ix,lo,hi in G)]
   d=tuple(tuple((3*i*j+2*i+j+seed)%9 for i in range(4)) for j in range(4))
   def literal(ts):
    obs={}
    for i,t in enumerate(ts):
     for word in w:
      r="".join(z for j,z in enumerate(word) if i!=j)
      obs.setdefault((r,t),set()).add(word)
    if max(map(len,obs.values()))>cap:return None
    c=[sum(p[int(x)] for x in t) for t in ts]
    v=tuple(sum(max(0,a-b) for a,b in zip(c,z)) for z in d)
    ins=tuple(i for i,a in enumerate(v) if a<=B)
    return F(min(sum(a[i] for i in ins) for a in ps),10),F(sum(a*b for a,b in zip(c,(8,1,1,1))),11),(v,ts,ins)
   pairs={a[:2] for ts in labeled(4) if (a:=literal(ts)) is not None}
   out=sorted((x for x in pairs if not any(y!=x and y[0]>=x[0] and y[1]<=x[1] for y in pairs)),key=lambda x:(-x[0],x[1]))
   got=interval_strata(w,(8,1,1,1),p,d,cap,B,tuple((F(a,10),F(b,10)) for a,b in bounds),tuple((i,F(a,10),F(b,10)) for i,a,b in G))
   self.assertEqual([x[:2] for x in got],out)
   for x in got:self.assertEqual(x,literal(x[2][1]))
   count+=1
  print(count,len(labeled(4)),"literal fixtures and trees per fixture; integral grid distributions independently checked")
