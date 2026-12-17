from itertools import product,combinations
from collections import Counter
import unittest
from boundary_budget import solve


def literal(B,k,e,f):
    n=sum(B);W=list(product('01',repeat=n))
    R=[r for r in product(*[[''.join(x) for l in range(b+1) for x in product('01',repeat=l)] for b in B]) if n-sum(map(len,r))<=e]
    chunks=[];a=0
    for b in B:chunks.append(range(a,a+b));a+=b
    M={w:{q for q in R if sum(min(sum(w[j]!=v for j,v in zip(idx,z)) for idx in combinations(C,len(z))) for C,z in zip(chunks,q))<=f} for w in W}
    return min(max(Counter(q for w in code for q in M[w]).values()) for code in combinations(W,k))


class Tests(unittest.TestCase):
    def test_all_literal_layouts(self):
        count=0
        for n,k,e,f in product((2,3,4),(2,4),(0,1),(0,1)):
            v=solve(n,k,e,f)
            for z in v['outcomes']:
                q=z['boundaries'];opts=[]
                for cuts in combinations(range(1,n),q):
                    c=(0,*cuts,n);B=[b-a for a,b in zip(c,c[1:])]
                    opts.append((literal(B,k,e,f),B));count+=1
                m=min(a for a,b in opts)
                self.assertEqual(z["minimum_worst_list"],m)
                self.assertEqual(sorted(x["block_widths"] for x in z["optimal_layouts"]),sorted(b for a,b in opts if a==m))
        self.assertEqual(count,112)
    def test_worked(self):
        a=solve(4,4,1,1)['outcomes']
        self.assertEqual([r['minimum_worst_list'] for r in a],[3,2,2,2])
        self.assertIn([2,2],[r['block_widths'] for r in a[1]['optimal_layouts']])
        with self.assertRaises(ValueError):solve(6,2,1,1)
