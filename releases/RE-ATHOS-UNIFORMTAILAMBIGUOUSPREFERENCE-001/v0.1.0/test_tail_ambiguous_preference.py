"""Independent literal line comparisons for a supplied elicitation cut."""
import unittest
from fractions import Fraction as F
from itertools import product,combinations
from tail_ambiguous_preference import build,fixture

def sample(v,p):
    z=sorted((x for x,n in zip(v,p) for _ in range(n)),reverse=True)
    a,b,c=(F(sum(z[:j]),j) for j in (10,5,2))
    return a,b-a,c-a

def intersections(lines):
    for (a,b,c),(d,e,f) in combinations(lines,2):
        det=b*f-e*c
        if det:
            yield F(c*d-a*f)/det,F(a*e-b*d)/det

def compare(menu,box,cut,epsilon):
    below=min(F(1),cut+epsilon);above=max(F(0),cut-epsilon)
    law=tuple(p for p in product(*(range(a,b+1) for a,b in box)) if sum(p)==10)
    env={n:set(sample(v,p) for p in law) for n,v in sorted(menu.items())}
    def corners(p):return p[0],p[0]+p[1],p[0]+p[2]
    for k,s in env.items():
        env[k]={a for a in s if not any(a!=b and all(x<=y for x,y in zip(corners(a),corners(b))) for b in s)}
    points=set()
    for z in env.values():
        lines=[(0,1,0),(0,0,1),(-1,1,1),(-below,0,1),(-above,0,1)]
        lines.extend(tuple(a-b for a,b in zip(p,q)) for p,q in combinations(z,2))
        points.update((x,y) for x,y in intersections(lines) if x>=0 and y>=0 and x+y<=1)
    # At each comparator's cells the candidate-minus-comparator is convex,
    # so all clipped vertices in this independently built list are sufficient.
    norms={p:{k:max(a+b*p[0]+c*p[1] for a,b,c in z) for k,z in env.items()} for p in points}
    low=min((max(z[k]-min(z.values()) for p,z in norms.items() if p[1]<=below),k) for k in env)
    high=min((max(z[k]-min(z.values()) for p,z in norms.items() if p[1]>=above),k) for k in env)
    return max(low[0],high[0]),low[1],high[1]

class Check(unittest.TestCase):
    def test_closed_form(self):
        for epsilon in (F(0),F(1,10),F(1,3)):
            a,f=fixture(epsilon)
            cut=(13+9*epsilon)/33;loss=F(6,11)+F(168,55)*epsilon
            self.assertEqual(a,dict(no_question=2,cut=cut,left="spiky",right="steady",worst=loss))
            self.assertEqual(f(cut),(loss,"spiky","steady"))
        for epsilon in (F(10,21),F(1,2),F(1)):
            self.assertEqual(fixture(epsilon)[0]["worst"],2)

    def test_row_oracle(self):
        for seed in range(6):
            menu={str(i):tuple(1+(seed*7+5*j+i*(j+1)+2*i*i)%12 for j in range(3)) for i in range(3)}
            box=((0,6),(1,6),(1,7)) if seed%2 else ((0,8),(0,7),(1,4))
            for e in (F(1,10),F(1,3)):
                result,check=build(menu,(1,F(1,2),F(1,5)),tuple((F(a,10),F(b,10)) for a,b in box),epsilon=e)
                for q in set(F(k,8) for k in range(9))|{result["cut"]}:
                    independent=compare(menu,box,q,e)
                    self.assertEqual(check(q),independent,(seed,q,e))
                    self.assertLessEqual(result["worst"],independent[0])
