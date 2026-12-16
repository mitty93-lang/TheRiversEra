from fractions import Fraction as F
from itertools import product
from pathlib import Path
import copy,json,subprocess,sys,unittest
from orbitmomentband import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def direct(s,p):
    paths=[(s["start"],s["capacity_j"],False,F(1))]
    for _ in range(s["steps"]):
        paths=[(b,min(s["capacity_j"],e-d),lost or d>e,w*(F(c)+F(k)*p))
               for a,e,lost,w in paths for x,b,d,c,k in s["outcomes"] if a==x]
    assert sum(w for _,_,_,w in paths)==1
    return sum(w for _,_,lost,w in paths if lost)

class Qualification(unittest.TestCase):
    def test_distinct_interior_and_endpoint_witnesses(self):
        r=solve(EX)
        self.assertEqual((r["minimum"]["risk"],r["minimum"]["placement"]),("0","active_bound"))
        self.assertEqual((r["maximum"]["risk"],r["maximum"]["placement"]),("1/8","strict_interior"))
    def test_band_boundaries_bind(self):
        r=solve(dict(EX,mean_band=["3/10","2/5"]))
        self.assertEqual([r[k]["risk"] for k in ("minimum","maximum")],["1/40","3/40"])
    def test_independent_exact_affine_fiber(self):
        grid=[(F(i,4),F(j,4)) for i in range(5) for j in range(i,5)]
        count=0
        for (lo,hi),v,h,flip in product(grid,[F(i,4) for i in range(5)],range(4),[False,True]):
            m=copy.deepcopy(EX["model"]);m["steps"]=h
            if flip:m["outcomes"]=[r[:3]+[str(F(r[3])+F(r[4])),str(-F(r[4]))] for r in m["outcomes"]]
            r=solve(dict(EX,model=m,mean_band=list(map(str,(lo,hi))),second_moment=str(v)))
            # Middle-point mass u gives masses (1-v-3u/4, u, v-u/4).
            a=max(F(0),4*(lo-v));b=min(4*v,4*(1-v)/3,4*(hi-v))
            if a>b:
                self.assertEqual(r["status"],"infeasible_for_declared_support")
            else:
                vals=[direct(m,p) for p in (F(0),F(1,2),F(1))]
                expected=sorted((1-v-3*u/4)*vals[0]+u*vals[1]+(v-u/4)*vals[2] for u in (a,b))
                for k,e in zip(("minimum","maximum"),expected):
                    self.assertEqual(F(r[k]["risk"]),e)
                    w=[(F(x),F(q)) for x,q in r[k]["weights"]]
                    self.assertEqual(sum(q for x,q in w),1)
                    self.assertEqual(sum(x*x*q for x,q in w),v)
                    self.assertLessEqual(lo,sum(x*q for x,q in w))
                    self.assertLessEqual(sum(x*q for x,q in w),hi)
                    self.assertEqual(sum(q*direct(m,x) for x,q in w),e)
            count+=1
        self.assertEqual(count,600)
    def test_valid_band_but_impossible_finite_support(self):
        r=solve(dict(EX,support=[0,1],mean_band=["1/2","1/2"]))
        self.assertEqual(r["status"],"infeasible_for_declared_support")
    def test_actual_cli(self):
        c=[sys.executable,"-B","-I",str(HERE/"orbitmomentband.py")]
        self.assertEqual(subprocess.run(c+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True).stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(c+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
