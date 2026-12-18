from fractions import Fraction as F
from functools import cache
from itertools import product
import unittest
from label_deadlines import solve

@cache
def all_trees(ids):
    # Enumerate every full ordered binary tree with nonempty state sets at leaves.
    options=[tuple((i,"") for i in ids)]
    for flags in product((0,1),repeat=len(ids)):
        if len(set(flags))<2:continue
        X=tuple(i for i,b in zip(ids,flags) if b==0)
        Y=tuple(i for i,b in zip(ids,flags) if b==1)
        for a in all_trees(X):
            for b in all_trees(Y):
                options.append(tuple(sorted([(i,"0"+t) for i,t in a]+[(i,"1"+t) for i,t in b])))
    return tuple(options)

def oracle(words,erasures,weights,prices,ceilings,K):
    observed=[(i,r,word) for i,place in enumerate(erasures) for word in words
              for r in ("".join(word[k] for k in range(len(word)) if k!=place),)]
    winners=[]
    for code in all_trees(tuple(range(len(weights)))):
        tags=tuple(t for _,t in code)
        costs=[sum(prices[int(a)] for a in t) for t in tags]
        if any(a>b for a,b in zip(costs,ceilings)):continue
        # Filter each receipt/tag's candidate originals from the literal transcript.
        if any(len({w for i,r,w in observed if tags[i]==t and r==obs})>K
               for t in set(tags) for obs in {r for _,r,_ in observed}):continue
        winners.append((F(sum(x*y for x,y in zip(costs,weights)),sum(weights)),tags))
    return min(winners,default=None)

class Exact(unittest.TestCase):
    def test_reference(self):
        n=0
        codebooks=[("0000","1000","0100","0010","0001"),("0000","1111","0101"),("0011","0101","1001","1110")]
        for words,weights,prices,ceilings,K in product(codebooks,((1,1,1,1),(8,1,1,1)),((1,3),(3,1)),((9,9,9,9),(6,3,4,8),(2,8,8,8)),(1,2,3)):
            e=(0,1,2,3)
            a=solve(words,e,weights,prices,ceilings,K)
            b=oracle(words,e,weights,prices,ceilings,K)
            self.assertEqual(None if a is None else a[0],None if b is None else b[0]);n+=1
        self.assertEqual(n,108)
        print(f"{n} exact model profiles; {len(all_trees((0,1,2,3)))} labeled trees per profile.")
    def test_edges(self):
        self.assertIsNone(solve(("00","10","01"),(0,1),(1,1),(1,3),(0,0),2))
        self.assertEqual(solve(("00","10"),(0,1),(1,1),(1,3),(0,0),2),(0,("","")))
        with self.assertRaises(ValueError):solve(("0",),(0,),(1,),(0,3),(1,),1)
