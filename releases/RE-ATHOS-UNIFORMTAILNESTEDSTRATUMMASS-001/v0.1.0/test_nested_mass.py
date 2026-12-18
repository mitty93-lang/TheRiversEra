import unittest,itertools
from fractions import Fraction as F
from tree_oracle import labeled
from nested_mass import nested
class Oracle(unittest.TestCase):
 def test_grid(self):
  w=("0000","1000","0100","0010","0001");count=0
  bounds=((0,6),(0,6),(1,8),(1,8))
  for seed,p,cap,B in itertools.product(range(4),((1,3),(3,1)),(1,2,3),(1,4)):
   H=((((0,1),F(1,10),F(6,10)),2),F(3+seed,10),F(9,10))
   top=((H,3),F(1),F(1))
   ps=[a for a in itertools.product(*(range(x,y+1) for x,y in bounds)) if sum(a)==10 and 1<=a[0]+a[1]<=6 and 3+seed<=sum(a[:3])<=9]
   d=tuple(tuple((3*i*j+2*i+j+seed)%9 for i in range(4)) for j in range(4))
   def literal(ts):
    obs={}
    for i,t in enumerate(ts):
     for word in w:
      r="".join(x for j,x in enumerate(word) if i!=j)
      obs.setdefault((r,t),set()).add(word)
    if max(map(len,obs.values()))>cap:return None
    c=[sum(p[int(x)] for x in t) for t in ts]
    v=tuple(sum(max(0,a-b) for a,b in zip(c,z)) for z in d)
    ins=tuple(i for i,a in enumerate(v) if a<=B)
    return F(min(sum(a[i] for i in ins) for a in ps),10),F(sum(a*b for a,b in zip(c,(8,1,1,1))),11),(v,ts,ins)
   pairs={a[:2] for ts in labeled(4) if (a:=literal(ts)) is not None}
   out=sorted((x for x in pairs if not any(y!=x and y[0]>=x[0] and y[1]<=x[1] for y in pairs)),key=lambda x:(-x[0],x[1]))
   got=nested(w,(8,1,1,1),p,d,cap,B,tuple((F(a,10),F(b,10)) for a,b in bounds),top)
   self.assertEqual([x[:2] for x in got],out)
   for x in got:self.assertEqual(x,literal(x[2][1]))
   count+=1
  print(count,len(labeled(4)),"literal model profiles and trees each")
