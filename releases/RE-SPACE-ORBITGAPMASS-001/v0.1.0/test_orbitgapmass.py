from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,subprocess,sys,unittest
from orbitgapmass import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def mass_solver(xs,window,m,w):
    n=len(xs); mat=[[F(1) for x in xs]+[F(1)],list(xs)+[m],[F(x>=window) for x in xs]+[w]]
    for j in range(n):
        p=next((i for i in range(j,3) if mat[i][j]),None)
        if p is None:return
        mat[j],mat[p]=mat[p],mat[j]
        mat[j]=[x/mat[j][j] for x in mat[j]]
        for i in range(3):
            if i!=j:
                a=mat[i][j];mat[i]=[x-a*y for x,y in zip(mat[i],mat[j])]
    if any(row[-1] for row in mat[n:]):return
    q=[row[-1] for row in mat[:n]]
    return q if min(q)>=0 else None

def finite(points,R,m,w):
    vals=[]
    for k in (1,2,3):
        for xs in combinations(sorted(points),k):
            z=mass_solver(xs,R,m,w)
            if z is not None:vals.append(sum(x*x*y for x,y in zip(xs,z)))
    return [min(vals),max(vals)] if vals else None

def check(test,law,L,R,m,w):
    rows=[(F(x),F(y)) for x,y in law]
    test.assertTrue(all(0<=x<=L or R<=x<=1 for x,y in rows))
    test.assertTrue(all(y>0 for x,y in rows))
    test.assertEqual(sum(y for x,y in rows),1)
    test.assertEqual(sum(x*y for x,y in rows),m)
    test.assertEqual(sum(y for x,y in rows if x>=R),w)
    return sum(x*x*y for x,y in rows)

class Qualification(unittest.TestCase):
    def test_example_sharp_and_interpolated(self):
        r=solve(EX)
        self.assertEqual(r["second_moment_interval"],["5/16","1/2"])
        self.assertEqual(check(self,r["target_law"],F(1,4),F(3,4),F(1,2),F(1,2)),F(3,8))
        self.assertEqual(solve(dict(EX,target_second_moment="1/4"))["target_status"],"outside_envelope")
    def test_independent_finite_primal_grid(self):
        n=0
        for (L,R),i,j in product([(F(1,4),F(3,4)),(F(1,3),F(1,2)),(0,F(2,3)),(F(1,4),1)],range(9),range(9)):
            m,w=F(i,8),F(j,8)
            s={k:str(v) for k,v in dict(left_cap=L,right_floor=R,mean=m,high_mass=w).items()}
            r=solve(s); pts={F(0),F(1),F(L),F(R),F(L)/2,(1+F(R))/2}
            if r["status"]=="mean_infeasible":self.assertIsNone(finite(pts,R,m,w))
            else:
                reported=list(map(F,r["second_moment_interval"]))
                for k,e in zip(("minimum_law","maximum_law"),reported):
                    self.assertEqual(check(self,r[k],L,R,m,w),e);pts.update(F(x) for x,_ in r[k])
                self.assertEqual(finite(pts,R,m,w),reported)
            n+=1
        self.assertEqual(n,324)
    def test_degenerate_bands_and_one_branch(self):
        self.assertEqual(solve(dict(EX,left_cap=0,right_floor=1))["second_moment_interval"],["1/2","1/2"])
        r=solve(dict(EX,high_mass=0,mean="1/8"))
        self.assertEqual(r["second_moment_interval"],["1/64","1/32"])
    def test_infeasible_and_invalid_distinct(self):
        self.assertEqual(solve(dict(EX,mean=0))["status"],"mean_infeasible")
        with self.assertRaises(ValueError):solve(dict(EX,left_cap=1,right_floor=0))
    def test_actual_cli_exact(self):
        c=[sys.executable,"-B","-I",str(HERE/"orbitgapmass.py")]
        self.assertEqual(subprocess.run(c+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True).stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(c+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
