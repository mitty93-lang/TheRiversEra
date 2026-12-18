import unittest
from itertools import product,permutations
from diagnostic_skip import compare
def literal(C,T,B):
 def policies(S,L,left,mode):
  out=[]
  for col in zip(*C):
   row=[col[i] for i in S]
   if all(x is not None for x in row):out.append(max(row))
  for pos,k in enumerate(L):
   if mode==2 and pos:break
   fee,obs=T[k]
   if fee>left:continue
   remain=tuple(x for x in L if x!=k) if mode==0 else L[pos+1:]
   children=[policies(g,remain,left-fee,mode) for o in obs if (g:=S&set(o))]
   out.extend(fee+max(q) for q in product(*children))
  return out
 S=set(range(len(C)));L=tuple(range(len(T)))
 return tuple(min((x for l in ([L] if k==0 else permutations(L)) for x in policies(S,l,B,k)),default=None) for k in (0,1,2))
class Exact(unittest.TestCase):
 def test_literal(self):
  for seed,B in product(range(14),range(5)):
   C=tuple(tuple(None if (i+2*j+seed)%11==0 else (3*i+5*j+seed*i*j)%13 for j in range(3)) for i in range(4))
   T=((1,((0,1),(2,3))),(1,((0,),(1,2,3))),(1+seed%2,((2,),(0,1,3))))
   self.assertEqual(compare(C,T,B),literal(C,T,B))
  print("70 independent literal policy and global ordering cases")
