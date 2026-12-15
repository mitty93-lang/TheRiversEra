from itertools import combinations
from math import prod
from random import Random
import unittest
from treecofactor import report

def oracle(n,edges):
    acc=0
    per=[0]*len(edges)
    for indexes in combinations(range(len(edges)),n-1):
        pairs=[edges[i] for i in indexes]
        seen={0}
        for _ in range(n):
            seen|={v for u,v,w in pairs if u in seen}|{u for u,v,w in pairs if v in seen}
        if len(seen)==n:
            wt=prod(w for u,v,w in pairs)
            acc+=wt
            for i in indexes:
                per[i]+=wt
    return acc,per

class TreeTests(unittest.TestCase):
    def test_cayley(self):
        for n in range(2,10):
            edges=[[i,j,1] for i,j in combinations(range(n),2)]
            self.assertEqual(report(dict(vertices=n,edges=edges,root=n-1,edge_queries=[]))['tree_weight_sum'],n**(n-2))
    def test_enumeration(self):
        rng=Random(1540)
        for n in range(1,7):
            for _ in range(24):
                edges=[[i,j,rng.randrange(1,8)] for i,j in combinations(range(n),2) if rng.randrange(2)]
                expected,per=oracle(n,edges)
                for r in range(n):
                    got=report(dict(vertices=n,edges=edges,root=r,edge_queries=list(range(len(edges)))))
                    self.assertEqual((got['tree_weight_sum'],[q['weight_sum_containing_edge'] for q in got['edge_queries']]),(expected,per))
    def test_duplicates_disconnected(self):
        with self.assertRaises(ValueError):
            report(dict(vertices=3,edges=[[0,1,2],[1,0,3]],root=0,edge_queries=[]))
        got=report(dict(vertices=3,edges=[[0,1,2]],root=0,edge_queries=[0]))
        self.assertEqual(got['tree_weight_sum'],0)
        self.assertIsNone(got['edge_queries'][0]['weighted_fraction'])
