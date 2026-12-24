from fractions import Fraction as F
from itertools import combinations,permutations,product
import json
from pathlib import Path
import subprocess
import sys
import unittest
from matrixlab import reduced


def determinant(a):
    n=len(a)
    total=0
    for p in permutations(range(n)):
        inversion=sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))
        term=(-1)**inversion
        for r,c in enumerate(p):
            term*=a[r][c]
        total+=term
    return total


def rank_reference(a):
    for n in range(min(len(a),len(a[0])),0,-1):
        for rows in combinations(a,n):
            for cols in combinations(range(len(a[0])),n):
                if determinant([[r[c] for c in cols] for r in rows]):
                    return n
    return 0


class Tests(unittest.TestCase):
    def test_all_ternary_2x3(self):
        for e in product((-1,0,1),repeat=6):
            a=[e[:3],e[3:]]
            ans=reduced([list(v) for v in a])
            self.assertEqual(ans["rank"],rank_reference(a))
            self.assertEqual(ans["rank"]+ans["nullity"],3)
            for x in ans["basis"]:
                self.assertEqual([sum(F(k)*F(v) for k,v in zip(row,x)) for row in a],[0,0])
    def test_fractional_exact(self):
        r=reduced([["1/2",1,0],[0,"-3/4",1]])
        self.assertEqual(r["basis"],[["-8/3","4/3","1"]])
        self.assertEqual(r["rank"],2)
    def test_zero_tall_and_full_rank(self):
        r=reduced([[0,0],[0,0],[0,0]])
        self.assertEqual(r["basis"],[["1","0"],["0","1"]])
        self.assertEqual(reduced([[0,1],[1,0]])["basis"],[])
    def test_explicit_basis_independence(self):
        r=reduced([[1,2,3,4],[2,4,6,8]])
        free=r["free_columns_zero_based"]
        self.assertEqual([[F(x[i]) for i in free] for x in r["basis"]],[[1,0,0],[0,1,0],[0,0,1]])
    def test_bad_shapes_or_entries(self):
        for a in ([],[[1],[2,3]],[[True]],[[1.1]],[["1/0"]]):
            with self.assertRaises((ValueError,ZeroDivisionError)): reduced(a)
    def test_cli(self):
        d=Path(__file__).parent
        r=subprocess.check_output([sys.executable,str(d/"matrixlab.py"),str(d/"example.json")])
        self.assertEqual(json.loads(r),json.loads((d/"EXPECTED.json").read_text()))

if __name__=="__main__":
    unittest.main()
