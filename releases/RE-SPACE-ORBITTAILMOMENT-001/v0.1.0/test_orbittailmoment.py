from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,subprocess,sys,unittest
from orbittailmoment import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def linear(xs,m,v):
    # Independent rational row elimination, including the overdetermined one/two-point cases.
    n=len(xs); mat=[[x**i for x in xs]+[z] for i,z in enumerate((F(1),m,v))]
    for j in range(n):
        p=next((i for i in range(j,3) if mat[i][j]),None)
        if p is None:return
        mat[j],mat[p]=mat[p],mat[j]
        mat[j]=[v/mat[j][j] for v in mat[j]]
        for i in range(3):
            if i!=j:
                v=mat[i][j];mat[i]=[a-v*b for a,b in zip(mat[i],mat[j])]
    if any(row[-1] for row in mat[n:]):return
    w=[row[-1] for row in mat[:n]]
    return w if min(w)>=0 else None

def finite(grid,m,v,t):
    vals=[]
    for n in (1,2,3):
        for xs in combinations(sorted(grid),n):
            ws=linear(xs,m,v)
            if ws is not None:vals.append(sum(w for x,w in zip(xs,ws) if x>=t))
    return max(vals)

class Qualification(unittest.TestCase):
    def test_all_three_regimes(self):
        r={k:solve(s) for k,s in EX.items()}
        self.assertEqual([r[k]["sharp_maximum"] for k in ("square","bounded","all")],["1/2","3/4","1"])
        self.assertEqual({r[k]["regime"] for k in r},{"square_majorant","bounded_three_point","entirely_above"})
    def test_exact_primal_dual_and_independent_lp(self):
        n=0
        for i,j,k in product(range(9),range(5),range(1,5)):
            m=F(i,8);v=m*m+(m-m*m)*F(j,4);t=F(k,5)
            x=solve({"mean":str(m),"second_moment":str(v),"threshold":str(t)})
            law=[(F(a),F(w)) for a,w in x["attaining_law"]]
            self.assertEqual(sum(a*w for a,w in law),m)
            self.assertEqual(sum(a*a*w for a,w in law),v)
            a,b,c=map(F,x["majorant_coefficients"])
            pts={F(0),F(1),t,F(1,3),F(2,3)}|{p for p,_ in law}
            if c and 0<=-b/(2*c)<=1:pts.add(-b/(2*c))
            for u in pts:self.assertGreaterEqual(a+b*u+c*u*u,int(u>=t))
            self.assertEqual(a+b*m+c*v,F(x["sharp_maximum"]))
            self.assertEqual(finite(pts,m,v,t),F(x["sharp_maximum"]))
            n+=1
        self.assertEqual(n,180)
    def test_exact_atom_counts_as_crossing(self):
        r=solve({"mean":"1/2","second_moment":"1/4","threshold":"1/2"})
        self.assertEqual(r["sharp_maximum"],"1")
    def test_invalid_threshold_or_moment(self):
        for s in (dict(EX["square"],threshold=0),dict(EX["square"],second_moment=1)):
            with self.assertRaises(ValueError):solve(s)
    def test_actual_cli_exact(self):
        c=[sys.executable,"-B","-I",str(HERE/"orbittailmoment.py")]
        self.assertEqual(subprocess.run(c+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True).stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(c+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
