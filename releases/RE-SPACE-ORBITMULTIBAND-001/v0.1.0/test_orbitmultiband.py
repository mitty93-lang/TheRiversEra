from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,subprocess,sys,unittest
from orbitmultiband import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
def independent(grids,masses,mean):
    vals=[]
    # Extreme finite grids have one atom per occupied band except for
    # at most one split, by the mass constraints and a single global mean.
    for points in product(*grids):
        m=sum(w*x for w,x in zip(masses,points));v=sum(w*x*x for w,x in zip(masses,points))
        if m==mean:vals.append(v)
        for i,grid in enumerate(grids):
            if not masses[i]:continue
            part=mean-m+masses[i]*points[i]
            old=v-masses[i]*points[i]**2
            for a,b in combinations(sorted(grid),2):
                x=(part-masses[i]*a)/(b-a)
                if 0<=x<=masses[i]:vals.append(old+(masses[i]-x)*a*a+x*b*b)
    return [min(vals),max(vals)] if vals else None

def check(test,law,bands,mean):
    rows=[(F(x),F(w)) for x,w in law]
    test.assertTrue(all(w>0 for x,w in rows))
    test.assertEqual(sum(x*w for x,w in rows),mean)
    test.assertEqual(sum(w for x,w in rows),1)
    for a,b,w in bands:test.assertEqual(sum(q for x,q in rows if a<=x<=b),w)
    return sum(x*x*w for x,w in rows)

class Qualification(unittest.TestCase):
    def test_synthetic_three_bands(self):
        r=solve(EX)
        self.assertEqual(r["second_moment_interval"],["59/200","19/50"])
        self.assertEqual(check(self,r["target_law"],[tuple(map(F,b)) for b in EX["bands"]],F(1,2)),F(1,3))
    def test_independent_finite_vertex_cases(self):
        samples=[[(0,F(1,5)),(F(2,5),F(3,5)),(F(4,5),1)],
                 [(0,F(1,4)),(F(1,2),F(1,2)),(F(3,4),1)]]
        n=0
        for elbows,i,j,m in product(samples,range(5),range(5),range(13)):
            if i+j>4:continue
            w=[F(i,4),F(j,4),F(4-i-j,4)];mean=F(m,12)
            bands=[(F(a),F(b),c) for (a,b),c in zip(elbows,w)]
            spec=dict(bands=[list(map(str,b)) for b in bands],mean=str(mean))
            r=solve(spec); grids=[{a,b,(a+b)/2} for a,b in elbows]
            if r["status"]=="mean_infeasible":self.assertIsNone(independent(grids,w,mean))
            else:
                e=list(map(F,r["second_moment_interval"]))
                for k,v in zip(("minimum_law","maximum_law"),e):
                    self.assertEqual(check(self,r[k],bands,mean),v)
                    for x,p in r[k]:
                        u=F(x);idx=next(i for i,(a,b) in enumerate(elbows) if a<=u<=b);grids[idx].add(u)
                self.assertEqual(independent(grids,w,mean),e)
            n+=1
        self.assertEqual(n,390)
    def test_zero_mass_and_invalid_overlap(self):
        r=solve({"bands":[[0,"1/4",0],["1/2","1/2",1]],"mean":"1/2"})
        self.assertEqual(r["second_moment_interval"],["1/4","1/4"])
        with self.assertRaises(ValueError):solve({"bands":[[0,"1/2","1/2"],["1/2",1,"1/2"]],"mean":"1/2"})
    def test_feasibility_distinctions(self):
        self.assertEqual(solve(dict(EX,mean=0))["status"],"mean_infeasible")
        self.assertEqual(solve(dict(EX,target_second_moment=0))["target_status"],"outside_envelope")
    def test_actual_cli_exact(self):
        c=[sys.executable,"-B","-I",str(HERE/"orbitmultiband.py")]
        self.assertEqual(subprocess.run(c+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True).stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(c+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
