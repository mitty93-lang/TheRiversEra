from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from orbitmassbox import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
X=list(map(F,("0","1/4","3/4","1")))

def independent(limits,m):
    (a,b),(c,d)=limits[:2]
    poly=[(a,c),(b,c),(b,d),(a,d)]
    def weights(u,v):
        z=1-u-v
        r=m-X[0]*u-X[1]*v
        w=(X[3]*z-r)/(X[3]-X[2])
        return u,v,w,z-w
    def clip(region,f):
        res=[]
        for s,t in zip(region,region[1:]+region[:1]):
            a,b=f(s),f(t)
            if a>=0:res.append(s)
            if (a<0<b or b<0<a):
                r=a/(a-b);res.append(tuple(x+r*(y-x) for x,y in zip(s,t)))
        return res
    for k in (2,3):
        a,b=limits[k]
        poly=clip(poly,lambda p:weights(*p)[k]-a)
        poly=clip(poly,lambda p:b-weights(*p)[k])
    v=[sum(x*x*w for x,w in zip(X,weights(*p))) for p in poly]
    return [min(v),max(v)] if v else None

def check(test,law,atoms,m):
    rows=[tuple(map(F,r)) for r in law]
    test.assertEqual(sum(w for x,w in rows),1)
    test.assertEqual(sum(x*w for x,w in rows),m)
    caps={F(x):(F(a),F(b)) for x,a,b in atoms}
    test.assertTrue(all(caps[x][0]<=w<=caps[x][1] for x,w in rows))
    return sum(x*x*w for x,w in rows)

class Qualification(unittest.TestCase):
    def test_synthetic_intervals(self):
        r=solve(EX)
        self.assertEqual(r["second_moment_interval"],["23/64","13/32"])
        self.assertEqual(check(self,r["target_law"],EX["atoms"],F(1,2)),F(3,8))
        repl=dict(EX,atoms=[[p,0,1] for p,l,h in EX["atoms"]])
        self.assertEqual(solve(repl)["second_moment_interval"],["5/16","1/2"])
    def test_independent_polygon_clipping(self):
        options=[(F(0),F(1)),(F(1,8),F(1,4)),(F(0),F(1,4)),(F(1,4),F(1,2))]
        for a,b,c,j in product(range(4),range(4),range(4),range(9)):
            limits=[options[a],options[b],options[c],options[(a+2*b+c)%4]];m=F(j,8)
            case={"atoms":[[str(x),str(o),str(p)] for x,(o,p) in zip(X,limits)],"mean":str(m)}
            r=solve(case);oracle=independent(limits,m)
            if oracle is None:self.assertIn(r["status"],("mean_infeasible","mass_infeasible"))
            else:
                self.assertEqual(list(map(F,r["second_moment_interval"])),oracle)
                for k,v in zip(("minimum_law","maximum_law"),oracle):self.assertEqual(check(self,r[k],case["atoms"],m),v)
    def test_infeasibility_and_boundary(self):
        self.assertEqual(solve({"atoms":[[0,0,"1/2"]],"mean":0})["status"],"mass_infeasible")
        self.assertEqual(solve({"atoms":[["1/4",0,1]],"mean":"1/4"})["second_moment_interval"],["1/16","1/16"])
        self.assertEqual(solve(dict(EX,mean=0))["status"],"mean_infeasible")
    def test_invalid_duplicate(self):
        with self.assertRaises(ValueError):solve(dict(EX,atoms=[[0,0,1],[0,0,1]]))
    def test_actual_cli(self):
        c=[sys.executable,"-B","-I",str(HERE/"orbitmassbox.py")]
        self.assertEqual(subprocess.run(c+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True).stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(c+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
