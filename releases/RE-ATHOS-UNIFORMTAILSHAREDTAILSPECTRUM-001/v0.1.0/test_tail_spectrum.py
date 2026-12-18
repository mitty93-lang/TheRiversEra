import unittest,itertools
from fractions import Fraction as F
from tree_oracle import labeled
from tail_spectrum import spectrum
class Oracle(unittest.TestCase):
 def test_literal(self):
  w=("0000","1000","0100","0010","0001");count=0
  bounds=((0,5),(0,6),(1,8),(1,8))
  ps=[p for p in itertools.product(*(range(a,b+1) for a,b in bounds)) if sum(p)==10]
  for seed,p,K,beta in itertools.product(range(2),((1,3),(3,1)),(2,3),(F(1,2),F(3,5))):
   d=tuple(tuple((3*i*j+2*i+j+seed)%9 for i in range(4)) for j in range(4))
   def val(ts):
    obs={}
    for i,t in enumerate(ts):
     for w0 in w:
      r="".join(x for j,x in enumerate(w0) if j!=i)
      obs.setdefault((r,t),set()).add(w0)
    if max(map(len,obs.values()))>K:return None
    c=[sum(p[int(x)] for x in t) for t in ts]
    v=tuple(sum(max(0,a-b) for a,b in zip(c,g)) for g in d)
    tail=int(beta*10); values=[]
    for P in ps:
     samples=sorted((x for x,k in zip(v,P) for _ in range(k)),reverse=True)
     values.append((F(sum(samples[:tail]),tail)+F(sum(samples[:2]),2))/2)
    return max(values),F(sum(a*b for a,b in zip(c,(8,1,1,1))),11),(v,ts)
   points={x[:2] for tags in labeled(4) if (x:=val(tags)) is not None}
   exact=sorted(x for x in points if not any(y!=x and y[0]<=x[0] and y[1]<=x[1] for y in points))
   got=spectrum(w,(8,1,1,1),p,d,K,((beta,F(1,2)),(F(1,5),F(1,2))),tuple((F(a,10),F(b,10)) for a,b in bounds),())
   self.assertEqual([x[:2] for x in got],exact)
   for x in got:self.assertEqual(x,val(x[2][1]))
   count+=1
  print(count,len(labeled(4)),"literal cases and trees per case; grid tail samples independently sorted")
