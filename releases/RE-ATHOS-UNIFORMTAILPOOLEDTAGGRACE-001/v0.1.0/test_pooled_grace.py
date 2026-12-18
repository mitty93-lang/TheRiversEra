from fractions import Fraction as F
from itertools import combinations, permutations, product
from functools import cache
import unittest
from pooled_grace import frontier
@cache
def shapes(n):
    if n==1:return (("",),)
    return tuple(tuple("0"+x for x in a)+tuple("1"+x for x in b)
                 for k in range(1,n) for a in shapes(k) for b in shapes(n-k))
@cache
def labeled(n):
    found=set()
    for per in permutations(range(n)):
        for flags in product((0,1),repeat=n-1):
            edges=(0,)+tuple(i+1 for i,b in enumerate(flags) if b)+(n,)
            groups=[per[i:j] for i,j in zip(edges,edges[1:])]
            for ts in shapes(len(groups)):
                found.add(tuple(dict((i,t) for group,t in zip(groups,ts) for i in group)[i] for i in range(n)))
    return found
def evaluate(ts,words,positions,w,p,c,K):
    obs={}
    for i,cod in zip(positions,ts):
        for word in words:
            literal="".join(x for j,x in enumerate(word) if j!=i)
            obs.setdefault((cod,literal),set()).add(word)
    if max(map(len,obs.values()))>K:return None
    costs=[sum(p[int(x)] for x in tag) for tag in ts]
    return sum(max(0,a-b) for a,b in zip(costs,c)),F(sum(a*b for a,b in zip(costs,w)),sum(w))
class Exact(unittest.TestCase):
    def test_oracle(self):
        codes=[("0000","1000","0100","0010","0001"),("0011","0101","1001","1110")]
        n=0
        for words,w,p,c,K in product(codes,((8,1,1,1),(1,1,1,1)),((1,3),(2,1)),((6,3,4,8),(3,2,6,6),(0,0,2,2)),(1,2,3)):
            data=words,(0,1,2,3),w,p,c,K
            pts={v for ts in labeled(4) if (v:=evaluate(ts,*data)) is not None}
            exact=sorted((g,e) for g,e in pts if not any((a,b)!=(g,e) and a<=g and b<=e for a,b in pts))
            out=frontier(*data)
            self.assertEqual([(g,e) for g,e,_ in out],exact)
            for g,e,ts in out:
                self.assertEqual(evaluate(ts,*data),(g,e))
                self.assertFalse(any(a!=b and b.startswith(a) for a,b in product(set(ts),repeat=2)))
            n+=1
        print(f"{n} profiles, {len(labeled(4))} literal labeled trees each.")
    def test_invalid(self):
        with self.assertRaises(ValueError):frontier(("00",),(0,),(1,),(0,1),(1,),1)
