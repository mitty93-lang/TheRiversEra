from fractions import Fraction as F
from itertools import combinations, permutations, product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from loadheadroom import scan

HERE=Path(__file__).resolve().parent


def vertices(limits,budget):
    n=len(limits)
    for chosen in product((0,1),repeat=n):
        xs=tuple(u*v for u,v in zip(limits,chosen))
        if sum(xs)<=budget:yield xs
        for j in range(n):
            rest=sum(xs)-xs[j]
            free=budget-rest
            if 0<=free<=limits[j]:yield xs[:j]+(free,)+xs[j+1:]


def direct(initial,rows,xs):
    f,m=initial,F(0)
    for (g,w,p,_),x in zip(rows,xs):
        f+=p+x
        m+=w*f
        f+=g*w*f
    return f,m


def oracle(spec):
    initial,fc,mc=map(F,(spec["initial_force"],spec["terminal_force_cap"],spec["mass_cap"]))
    tagged=[((i+1,j+1),tuple(map(F,r))) for i,c in enumerate(spec["chains"]) for j,r in enumerate(c)]
    winners=[]; inspected=0
    for option in permutations(tagged):
        order,rows=zip(*option)
        if any(order.index((i,j))>order.index((i,j+1)) for i,c in enumerate(spec["chains"],1) for j in range(1,len(c))):
            continue
        limits=[r[3] for r in rows]
        xs=sorted({sum(c) for k in range(len(limits)+1) for c in combinations(limits,k)})
        def at(q):
            nonlocal inspected
            f=[];m=[]
            for v in set(vertices(limits,q)):
                t,s=direct(initial,rows,v);f.append(t);m.append(s);inspected+=1
            return max(f),max(m)
        outcomes=[at(q) for q in xs]
        f0,m0=outcomes[0]
        if f0>fc or m0>mc:continue
        roots=[]
        for dim,cap in enumerate((fc,mc)):
            upper=xs[-1]
            for i in range(1,len(xs)):
                if outcomes[i][dim]>cap:
                    a,b=xs[i-1],xs[i];lo,hi=outcomes[i-1][dim],outcomes[i][dim]
                    upper=a+(cap-lo)*(b-a)/(hi-lo)
                    break
            roots.append(upper)
        b=min(roots)
        winners.append((-b,m0,f0,order,roots,at(b)))
    return (min(winners) if winners else None),inspected


class Tests(unittest.TestCase):
    def test_exhaustive_vertex_oracle(self):
        inspections=0
        for g in product((-1,0,1),repeat=3):
            for frac in ("9/4","3"):
                spec={"initial_force":"2","terminal_force_cap":"4","mass_cap":frac,
                      "chains":[[[str(a),"1/4",str(i%2),str((i+1)%3)]]
                                for i,a in enumerate(g)]}
                result=scan(spec)["optimum"]
                expected,count=oracle(spec);inspections+=count
                if expected is None:self.assertIsNone(result);continue
                budget,_,_,order,roots,risk=expected
                self.assertEqual(F(result["max_shared_budget"]),-budget)
                self.assertEqual(result["order"],[list(p) for p in order])
                self.assertEqual([F(result[k]) for k in ("force_cap_budget","mass_cap_budget")],roots)
                self.assertEqual(tuple(F(result[k]) for k in ("worst_force_at_budget","worst_mass_at_budget")),risk)
        self.assertEqual(inspections,4753)

    def test_exact_boundary_and_unconstrained(self):
        s={"initial_force":"1","terminal_force_cap":"2","mass_cap":"2","chains":[[[0,1,0,1],[0,1,0,1]]]}
        self.assertEqual(scan(s)["optimum"]["max_shared_budget"],"0")
        self.assertEqual(scan(s)["optimum"]["limiting_factors"],["mass_cap"])
        s.update(terminal_force_cap="10",mass_cap="10")
        self.assertEqual(scan(s)["optimum"]["max_shared_budget"],"2")
        self.assertEqual(scan(s)["optimum"]["limiting_factors"],["per_segment_limits"])
        s["mass_cap"]="1"
        self.assertIsNone(scan(s)["optimum"])

    def test_real_cli(self):
        got=subprocess.check_output([sys.executable,"-I","-B","loadheadroom.py","EXAMPLE.json"],cwd=HERE)
        self.assertEqual(got,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        ret=subprocess.run([sys.executable,"-I","-B","loadheadroom.py","INVALID.json"],cwd=HERE,capture_output=True)
        self.assertEqual(ret.returncode,2)
        self.assertIn(b"invalid mass coefficient",ret.stderr)

    def test_zero_capacity_and_enumeration_bound(self):
        q={"initial_force":1,"terminal_force_cap":3,"mass_cap":3,"chains":[[[0,1,0,0]]]}
        self.assertEqual(scan(q)["optimum"]["max_shared_budget"],"0")
        self.assertEqual(scan(q)["optimum"]["limiting_factors"],["per_segment_limits"])
        q["chains"]=[[[0,1,0,1]]*2]*5
        with self.assertRaisesRegex(ValueError,"legal order budget exceeded"):scan(q)
